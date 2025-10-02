-- CreateTable
CREATE TABLE "CommentScore" (
    "id" TEXT NOT NULL,
    "targetId" TEXT NOT NULL,
    "comparisonId" TEXT NOT NULL,
    "score" DOUBLE PRECISION NOT NULL,

    CONSTRAINT "CommentScore_pkey" PRIMARY KEY ("id")
);

-- AddForeignKey
ALTER TABLE "CommentScore" ADD CONSTRAINT "CommentScore_targetId_fkey" FOREIGN KEY ("targetId") REFERENCES "Comment"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "CommentScore" ADD CONSTRAINT "CommentScore_comparisonId_fkey" FOREIGN KEY ("comparisonId") REFERENCES "Comment"("id") ON DELETE CASCADE ON UPDATE CASCADE;
