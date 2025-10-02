import axios from "axios";
import { PrismaClient } from "@prisma/client";
const prisma = new PrismaClient();

export default async function handler(req, res) {
  if (req.method === "POST") {
    try {
      const userId = req.body.user;
      const slackUser = userId
        ? await prisma.slackUser.findUnique({ where: { userId: userId } })
        : null;
      // console.log("found slack user:", slackUserTeamId);

      const config = {
        headers: {
          "content-type": "application/json",
          Authorization: `Bearer ${slackUser.accessToken}`,
        },
      };

      const slack_res = await axios.post(
        process.env.SLACK_OAUTH_UNINSTALL_URL,
        { app_id: slackUser.authObject.app_id, team_id: slackUser.teamId },
        config
      );

      slack_res.data && console.log(slack_res.data);

      //TODO: Write slack data to database
      //create user
      // add team
      // retail auth object

      if (slack_res.data && slack_res.data.ok) {
        // add to database:
        const nullifiedUser = await prisma.slackUser.update({
          where: { userId: userId },

          authObject: {},
          accessToken: null,
          botId: null,
          botUserId: null,
          teamName: null,
          teamId: null,
          accessToken: null,
          slackUserId: null,
        });

        // console.log(`nullified User: ${nullifiedUser.data}`);
        // res.status(200).json(slack_res.data);
      } else {
        throw new Error();
      }
    } catch (error) {
      console.error("\n\n\n\n\n\n\n\n\n", error);
      res.status(500).json({ messgae: "something went wrong" });
    }
  } else {
    res.setHeader("Allow", ["POST"]);
    res
      .status(405)
      .json({ message: `HTTP method ${req.method} is not supported.` });
  }
}
