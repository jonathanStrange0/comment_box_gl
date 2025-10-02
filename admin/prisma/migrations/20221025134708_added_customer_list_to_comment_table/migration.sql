-- AlterTable
ALTER TABLE "Comment" ADD COLUMN     "createdAt" TIMESTAMP(3) DEFAULT CURRENT_TIMESTAMP,
ADD COLUMN     "customers" TEXT[],
ADD COLUMN     "updatedAt" TIMESTAMP(3);
