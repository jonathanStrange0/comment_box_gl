/*
  Warnings:

  - Added the required column `enterpriseId` to the `CommentScore` table without a default value. This is not possible if the table is not empty.

*/
-- AlterTable
ALTER TABLE "CommentScore" ADD COLUMN     "enterpriseId" TEXT NOT NULL;

-- AddForeignKey
ALTER TABLE "CommentScore" ADD CONSTRAINT "CommentScore_enterpriseId_fkey" FOREIGN KEY ("enterpriseId") REFERENCES "Enterprise"("id") ON DELETE CASCADE ON UPDATE CASCADE;
