import axios from "axios";
import FormData from "form-data";
import { PrismaClient } from "@prisma/client";
const prisma = new PrismaClient();

export default async function handler(req, res) {
  // const session = await getSession({ req });
  // console.log("Session Object:", session)
  // if (!session) {
  //   return res
  //     .status(404)
  //     .json({ message: "Unauthorized - please login or create an account" });
  // }

  if (req.method === "GET") {
    try {
      const config = {
        headers: {
          "content-type": "application/x-www-form-urlencoded",
        },
      };
      const code = req.query.code;
      const userId = req.query.state;
      console.log("state:", userId);
      const form = new FormData();
      form.append("client_id", process.env.NEXT_PUBLIC_SLACK_CLIENT_ID);
      form.append("client_secret", process.env.SLACK_CLIENT_SECRET);
      form.append("code", code);
      form.append("grant_type", "authorization_code");
      form.append("redirect_uri", process.env.NEXT_PUBLIC_SLACK_REDIRECT_URL);

      const slack_res = await axios.post(
        process.env.SLACK_OAUTH_EXCHANGE_URL,
        form,
        config
      );

      slack_res.data && console.log(slack_res.data);

      //TODO: Write slack data to database
      //create user
      // add team
      // retail auth object
      const bot_data = await axios.get("https://slack.com/api/auth.test", {
        headers: {
          "content-type": "application/json",
          Authorization: `Bearer ${slack_res.data.access_token}`,
        },
      });
      bot_data.data && console.log(bot_data.data);

      if (slack_res.data && slack_res.data.ok) {
        if (bot_data.data && bot_data.data.ok) {
          // add to database:
          const slackUser = await prisma.slackUser.upsert({
            where: { userId: userId },
            create: {
              authObject: slack_res.data,
              teamId: slack_res.data.team.id,
              teamName: slack_res.data.team.name,
              accessToken: slack_res.data.access_token,
              slackUserId: slack_res.data.authed_user.id,
              botId: bot_data.data.bot_id,
              botUserId: bot_data.data.user_id,
              userId: userId,
            },
            update: {
              authObject: slack_res.data,
              accessToken: slack_res.data.access_token,
              botId: bot_data.data.bot_id,
              botUserId: bot_data.data.user_id,
            },
          });
        }
        console.log("we should redirect now...");
        res.redirect(`${process.env.HOST}?slack_install=ok`);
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
