/** @jsx jsx */
import { jsx } from "theme-ui";
import { Container, Grid } from "theme-ui";
import SectionHeader from "../components/section-header";
import FeatureCardColumn from "components/feature-card-column.js";
import Performance from "assets/key-feature/performance.svg";
import Partnership from "assets/key-feature/partnership.svg";
import stack from "assets/key-feature/stack.svg";
import Support from "assets/key-feature/support.svg";

const data = [
  {
    id: 1,
    imgSrc: Performance,
    altText: "Save Time",
    title: "Plan Less. Build More.",
    text: "Streamline your product development process and bringing your customers the features they need when they need them - Now.",
  },
  {
    id: 2,
    imgSrc: Partnership,
    altText: "Data Informed",
    title: "Data Informed",
    text: "Quickly collate feedback and make better decisions about what to prioritize and bring to market.",
  },
  {
    id: 3,
    imgSrc: stack,
    altText: "Tech Stack",
    title: "Your Stack",
    text: "Break down the silos. Connect to your existing stack and collect the valuble feedback from locked in them.",
  },
  {
    id: 4,
    imgSrc: Support,
    altText: "Close the Loop",
    title: "Close the Loop",
    text: "Don't just scream into the void - Let your all your teams know when decisions are made based on product feedback.",
  },
];

export default function KeyFeature() {
  return (
    <section sx={{ variant: "section.keyFeature" }} id='feature'>
      <Container>
        <SectionHeader
          slogan='Hear What Your Users Are Saying'
          title='Turn feedback into insights'
        />

        <Grid sx={styles.grid}>
          {data.map((item) => (
            <FeatureCardColumn
              key={item.id}
              src={item.imgSrc}
              alt={item.altText}
              title={item.title}
              text={item.text}
            />
          ))}
        </Grid>
      </Container>
    </section>
  );
}

const styles = {
  grid: {
    width: ["100%", "80%", "100%"],
    mx: "auto",
    gridGap: [
      "35px 0",
      null,
      "40px 40px",
      "50px 60px",
      "30px",
      "50px 40px",
      "55px 90px",
    ],
    gridTemplateColumns: [
      "repeat(1,1fr)",
      null,
      "repeat(2,1fr)",
      null,
      "repeat(4,1fr)",
    ],
  },
};
