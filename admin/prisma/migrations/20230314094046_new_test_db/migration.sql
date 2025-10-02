/*
  Warnings:

  - A unique constraint covering the columns `[SlackTeamId]` on the table `Enterprise` will be added. If there are existing duplicate values, this will fail.

*/
-- CreateIndex
CREATE UNIQUE INDEX "Enterprise_SlackTeamId_key" ON "Enterprise"("SlackTeamId");
