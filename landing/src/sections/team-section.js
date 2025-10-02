/** @jsx jsx */
import { jsx } from "theme-ui";
import { Container, Grid } from "theme-ui";
import SectionHeader from "components/section-header";
import TeamCard from "components/team-card";
import { FaFacebookF, FaTwitter, FaInstagram } from "react-icons/fa";

import jm from "assets/team/jonathan_mucha_headshot.png";
import jb from "assets/team/john_brown_headshot.png";

const data = [
  {
    id: 1,
    imgSrc: jm,
    altText: "Jonathan Mucha",
    title: "Jonathan Mucha",
    designation: "CEO & Founder",
    socialProfile: [
    
    ],
  },
  {
    id: 2,
    imgSrc: jb,
    altText: "John Brown",
    title: "John Brown",
    designation: "CCO & Founder",
    socialProfile: [
      
    ],
  },
];

export default function TeamSection() {
  return (
    <section>
      <Container>
        <SectionHeader
          slogan='Who we are'
          title='Meet the Team'
        />

        <Grid sx={styles.grid}>
          {data.map((item) => (
            <TeamCard
              key={`team--key${item.id}`}
              src={item.imgSrc}
              altText={item.altText}
              title={item.title}
              designation={item.designation}
              social={item.socialProfile}
            />
          ))}
        </Grid>
      </Container>
    </section>
  );
}

const styles = {
  grid: {
    mt: [0, null, -6, null, -4],
    gridGap: ["35px 0px", null, 0, null, null, "30px 35px"],
    gridTemplateColumns: [
      "repeat(2,1fr)",
      null,
      "repeat(2,1fr)",
      null,
      "repeat(2,1fr)",
    ],
  },
};
