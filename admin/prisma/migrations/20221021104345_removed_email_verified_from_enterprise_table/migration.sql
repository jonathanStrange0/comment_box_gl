/*
  Warnings:

  - You are about to drop the column `emailVerified` on the `Enterprise` table. All the data in the column will be lost.
  - You are about to drop the column `ownerId` on the `User` table. All the data in the column will be lost.

*/
-- DropForeignKey
ALTER TABLE "User" DROP CONSTRAINT "User_ownerId_fkey";

-- AlterTable
ALTER TABLE "Enterprise" DROP COLUMN "emailVerified";

-- AlterTable
ALTER TABLE "User" DROP COLUMN "ownerId",
ADD COLUMN     "enterpriseId" TEXT;

-- CreateTable
CREATE TABLE "SlackAuth" (
    "id" TEXT NOT NULL,
    "authObject" JSONB,
    "teamId" TEXT,
    "teamName" TEXT,
    "botId" TEXT,
    "botUserId" TEXT,
    "accessToken" TEXT,
    "slackUserId" TEXT,
    "createdAt" TIMESTAMP(3) DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3),
    "outputChannel" TEXT,
    "enterpriseId" TEXT,

    CONSTRAINT "SlackAuth_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "SlackAuth_enterpriseId_key" ON "SlackAuth"("enterpriseId");

-- AddForeignKey
ALTER TABLE "User" ADD CONSTRAINT "User_enterpriseId_fkey" FOREIGN KEY ("enterpriseId") REFERENCES "Enterprise"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "SlackAuth" ADD CONSTRAINT "SlackAuth_enterpriseId_fkey" FOREIGN KEY ("enterpriseId") REFERENCES "Enterprise"("id") ON DELETE CASCADE ON UPDATE CASCADE;
