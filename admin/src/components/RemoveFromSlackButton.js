import { Button } from "@mui/material";
import axios from "axios";
import React from "react";

const RemoveFromSlackButton = ({ user }) => {
  const onClick = async (user) => {
    const data = await axios.post(
      "http://localhost:3000/api/oauth/slack/uninstall",
      { user: user.id }
    );

    return true;
  };
  return <Button>RemoveFromSlackButton</Button>;
};

export default RemoveFromSlackButton;
