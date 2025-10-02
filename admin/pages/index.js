import * as React from "react";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import ProTip from "../src/ProTip";
import Link from "../src/Link";
import Copyright from "../src/Copyright";
import AddToSlackButton from "../src/components/AddToSlackButton";
import { Button } from "@mui/material";
import { signIn } from "next-auth/react";
import { getSession } from "next-auth/react";
import { PrismaClient } from "@prisma/client";
import { useSession, signOut } from "next-auth/react";

const prisma = new PrismaClient();

export default function Index({ authedUser, slackUser }) {
  const [showModal, setShowModal] = React.useState(false);

  const { data: session, status } = useSession();
  const user = session?.user;
  console.log("User:", user);
  console.log("authedUser", authedUser);
  console.log("NEXT_PUBLIC_NGROK_HOST", process.env.NEXT_PUBLIC_NGROK_HOST)
  const signInWithGoogle = () => {
    // setDisabled(true);
    // Perform sign in
    signIn("google", {
      callbackUrl: `${process.env.NEXT_PUBLIC_NGROK_HOST}/api/auth/callback/google`,
    })
  };

  return (
    <Container maxWidth='sm'>
      <Box sx={{ my: 4 }}>
        <Typography variant='h4' component='h1' gutterBottom>
          Comment Box POC
        </Typography>
        <Link href='/about' color='secondary'>
          Go to the about page
        </Link>
        {session ? (
          <Button onClick={() => signOut({callbackUrl: process.env.NEXT_PUBLIC_NGROK_HOST})}>SignOut</Button>
        ) : (
          <Button onClick={signInWithGoogle}>Login</Button>
        )}
        {session &&
          (slackUser ? (
            <p>Slack Connected successfully</p>
          ) : (
            <AddToSlackButton state={authedUser?.id} />
          ))}
          <p>testing hot reload again</p>

        <Copyright />
      </Box>
    </Container>
  );
}

export async function getServerSideProps(context) {
  const session = await getSession(context);
  // if (!session) {
  //   return {
  //     redirect: {
  //       destination: "/",
  //       permanent: false,
  //     },
  //   };
  // }

  const authedUser = session && await prisma.user.findUnique({
    where: { email: session.user.email },
  });
  const slackUser = authedUser
    ? await prisma.slackUser.findUnique({ where: { userId: authedUser.id } })
    : null;
  console.log("server props authed user", authedUser);

  return {
    props: {
      authedUser: JSON.parse(JSON.stringify(authedUser)),
      slackUser: slackUser && slackUser.slackUserId,
    },
  };
}
