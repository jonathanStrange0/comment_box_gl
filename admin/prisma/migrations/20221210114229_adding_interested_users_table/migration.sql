-- CreateTable
CREATE TABLE "PotentialUsers" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3),

    CONSTRAINT "PotentialUsers_pkey" PRIMARY KEY ("id")
);
