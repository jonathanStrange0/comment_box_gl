/*
  Warnings:

  - Added the required column `slackUserId` to the `SlackUser` table without a default value. This is not possible if the table is not empty.

*/
-- AlterTable
ALTER TABLE "SlackUser" ADD COLUMN     "slackUserId" TEXT NOT NULL;
