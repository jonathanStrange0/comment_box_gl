/** @jsx jsx */
import { jsx } from 'theme-ui';
import { Container, Grid } from 'theme-ui';
import SectionHeader from 'components/section-header';
import FeatureCard from 'components/feature-card.js';
import Performance from 'assets/feature/performance.svg';
import Partnership from 'assets/feature/partnership.svg';
import Subscription from 'assets/feature/subscription.svg';
import Support from 'assets/feature/support.svg';

const data = [
  {
    id: 1,
    imgSrc: Performance,
    altText: 'Fast Performance',
    title: 'Capture',
    text:
      'User feedback comes from anywhere: Slack, Email, Zoom, Zendesk. Capture this feedback in the channel where it arrives. ',
  },
  {
    id: 2,
    imgSrc: Partnership,
    altText: 'Pro Subscription',
    title: 'Enrich',
    text:
      'You have data on your customers stored in many different locations: Your CRM, Calendar, and marketing tools for instance. Insights are possible when you use this data to get a deeper view of the feedback your customers give you.',
  },
  {
    id: 3,
    imgSrc: Subscription,
    altText: 'Partnership deal',
    title: 'Organize',
    text:
      "Whether it's Jira, Shortcut, Sheets, or something else, the tools you use to plan your work are a deep part of your process. Don't change it, work with it! Each piece of feedback can be viewed as a story in an epic, or a row in a sheet. Keep doing what you're doing, but do it better.",
  },
  {
    id: 4,
    imgSrc: Support,
    altText: 'Customer Support',
    title: 'Deliver',
    text:
      "Building your roadmap is no longer a chore: Your feedback is captured and enriched with data about customer value, and similar requests are grouped together for easy analysis. Your ship is pointed in the right direction. Execute your roadmap, and let your whole team know what's happening. ",
  },
];

export default function Feature() {
  return (
    <section sx={{ variant: 'section.feature' }}>
      <Container>
        <SectionHeader
          slogan="Turn Insights Into A Roadmap"
          title="Delight your users every release"
        />

        <Grid sx={styles.grid}>
          {data.map((item) => (
            <FeatureCard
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
    pt: [0, null, null, null, null, null, 2],
    px: [5, 6, 0, null, 7, 8, 7],
    gridGap: [
      '40px 0',
      null,
      '45px 30px',
      null,
      '60px 50px',
      '70px 50px',
      null,
      '80px 90px',
    ],
    gridTemplateColumns: ['repeat(1,1fr)', null, 'repeat(2,1fr)'],
  },
};
