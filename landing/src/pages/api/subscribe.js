// import { dbConnect } from "../../util/dbConnect";
const uuid = require("uuid");
import { PrismaClient } from "@prisma/client";
const prisma = new PrismaClient();

export default async (req, res) => {
  // const knex = await dbConnect();
  if (req.method === "POST") {
    // console.log(req.body);
    try {
      //save info to db
      const buffer = Buffer.alloc(16);
      uuid.v4({}, buffer);

      // const entry = await knex("PotentialUsers").insert({
      //   id: buffer.toString("hex"),
      //   email: req.body.email,
      // });

      const entry = await prisma.potentialUsers.create({
        data: {
          id: buffer.toString("hex"),
          email: req.body.email,
        },
      });
      //return value
      res.status(200).json(entry);
    } catch (error) {
      console.error(error);
      res && res.status(500).send(error);
    }
  }
};
