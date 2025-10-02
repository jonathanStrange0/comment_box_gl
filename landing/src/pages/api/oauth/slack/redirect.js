import axios from "axios";
import FormData from "form-data";
import { PrismaClient } from "@prisma/client";
require("dotenv").config();
const prisma = new PrismaClient();
const uuid = require("uuid");

export default async function handler(req, res) {
  if (req.method === "GET") {
    try {
      const config = {
        headers: {
          "content-type": "application/x-www-form-urlencoded",
        },
      };
      const code = req.query.code;
      const userId = req.query.state;
      const form = new FormData();
      form.append("client_id", process.env.NEXT_PUBLIC_SLACK_CLIENT_ID);
      form.append("client_secret", process.env.SLACK_CLIENT_SECRET);
      form.append("code", code);
      form.append("grant_type", "authorization_code");
      form.append("redirect_uri", process.env.NEXT_PUBLIC_SLACK_REDIRECT_URL);

      console.log('database url', process.env.DATABASE_URL)
      const slack_res = await axios.post(
        process.env.SLACK_OAUTH_EXCHANGE_URL,
        form,
        config
      );

      console.log("Slack response", slack_res.data);

      // chect for enterprise:
      var ent = await prisma.enterprise.findFirst({
        where: { SlackTeamId: slack_res.data.team.id },
      });

      if (!ent) {
        ent = await axios.post(
          `${process.env.API_URL}/db/enterprise`,
          {
            name: slack_res.data.team.name,
            slackTeamId: slack_res.data.team.id,
          },
          {
            headers: { "content-type": "application/json" },
          }
        );
        ent = ent.data;
      }

      const token = await axios.post(`${process.env.API_URL}/db/token`, {
        enterprise_id: ent.id,
      });
      console.log("token:", token.data);

      //get user data:
      const slack_user = await axios.get(
        `https://slack.com/api/users.info?user=${slack_res.data.authed_user.id}`,
        { headers: { Authorization: `Bearer ${slack_res.data.access_token}` } }
      );

      //   console.log(`slack_user: ${slack_user}`, slack_user.data.user.profile);
      // check for user in our system:
      let user = undefined;
      if (slack_user.data.ok) {
        user = await prisma.user.findFirst({
          where: { email: slack_user.data.user.profile.email },
        });
      }
      //   console.log(`user:`, user);
      //create user if needed
      if (!user) {
        const userId = Buffer.alloc(16);
        uuid.v4({}, userId);
        user = await prisma.user.create({
          data: {
            id: userId.toString("hex"),
            name: slack_user && slack_user.real_name,
            enterpriseId: ent && ent.id,
            email: slack_user.data.user.profile.email,
          },
        });
      }

      // add team
      // test auth object
      const bot_data = await axios.get("https://slack.com/api/auth.test", {
        headers: {
          "content-type": "application/json",
          Authorization: `Bearer ${slack_res.data.access_token}`,
        },
      });
      // bot_data.data && console.log("bot data", bot_data.data);

      if (slack_res.data && slack_res.data.ok) {
        if (bot_data.data && bot_data.data.ok) {
          // create output sheet:
          let sheet_res;
          try {
            sheet_res = await axios.post(
              `${process.env.API_URL}/google/output_sheet/${user.id}`,
              {},
              {
                headers: {
                  Authorization: `Bearer ${token.data.access_token}`,
                },
              }
            );
          } catch (error) {
            // check to make sure there will be a sheet id to record
            error.response.status != "409"
              ? (sheet_res = sheet_res.data)
              : (sheet_res = { user_id: user.id, sheet_id: "" });
          }

          const slackUserId = Buffer.alloc(16);
          uuid.v4({}, slackUserId);
          // add to database:
          const slackUser = await prisma.slackUser.upsert({
            where: { userId: user.id },
            create: {
              id: slackUserId.toString("hex"),
              authObject: slack_res.data,
              teamId: slack_res.data.team.id,
              teamName: slack_res.data.team.name,
              accessToken: slack_res.data.access_token,
              slackUserId: slack_res.data.authed_user.id,
              botId: bot_data.data.bot_id,
              botUserId: bot_data.data.user_id,
              userId: user.id,
              outputChannel: sheet_res.sheet_id,
              createdAt: new Date().toISOString(),
              updatedAt: new Date().toISOString(),
            },
            update: {
              authObject: slack_res.data,
              accessToken: slack_res.data.access_token,
              botId: bot_data.data.bot_id,
              botUserId: bot_data.data.user_id,
              updatedAt: new Date().toISOString(),
              outputChannel: sheet_res.sheet_id,
            },
          });

          //create/update slack auth object
          const slackAuthId = Buffer.alloc(16);
          uuid.v4({}, slackAuthId);
          const slackAuth = await prisma.slackAuth.upsert({
            where: { enterpriseId: ent.id },
            create: {
              id: slackAuthId.toString("hex"),
              authObject: slack_res.data,
              teamId: slack_res.data.team.id,
              teamName: slack_res.data.team.name,
              accessToken: slack_res.data.access_token,
              slackUserId: slack_res.data.authed_user.id,
              botId: bot_data.data.bot_id,
              botUserId: bot_data.data.user_id,
              enterpriseId: ent.id,
              outputChannel: sheet_res.sheet_id,
              createdAt: new Date().toISOString(),
              updatedAt: new Date().toISOString(),
            },
            update: {
              authObject: slack_res.data,
              accessToken: slack_res.data.access_token,
              botId: bot_data.data.bot_id,
              botUserId: bot_data.data.user_id,
              enterpriseId: ent.id,
              updatedAt: new Date().toISOString(),
              outputChannel: sheet_res.sheet_id,
            },
          });
        }
        // console.log("we should redirect now...");
        res.redirect(`/?slack_install=ok`);
        // res.status(200).json(slack_res.data);
      } else {
        throw new Error();
      }
    } catch (error) {
      console.error("\n\n\n\n\n\n\n\n\n", error);
      res.status(500).json({ messgae: "something went wrong" });
    }
  } else {
    res.setHeader("Allow", ["GET"]);
    res
      .status(405)
      .json({ message: `HTTP method ${req.method} is not supported.` });
  }
}
