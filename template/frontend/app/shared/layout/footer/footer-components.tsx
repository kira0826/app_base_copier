import { useState } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Link from '@mui/material/Link';
import Accordion from '@mui/material/Accordion';
import AccordionSummary from '@mui/material/AccordionSummary';
import AccordionDetails from '@mui/material/AccordionDetails';
import Grid from '@mui/material/Grid';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import { FooterItem } from 'app/shared/util/footer-utils';
import { translate } from 'app/shared/i18n';

export const DesktopView = ({ section }: { section: FooterItem }) => (
  <Grid size={12}>
    <Grid container sx={{ justifyContent: 'left' }} size={12}>
      <Grid>
        <Typography variant="subtitle1" sx={{ color: 'white', fontWeight: 800 }}>
          {translate(section.title)}
        </Typography>
        <Box
          sx={{
            height: '1px',
            backgroundColor: 'white',
            width: '100%',
            mt: { md: 0.5, lg: 0.75, xl: 1 },
            mb: { md: 1, lg: 1.5, xl: 2 },
          }}
        />
      </Grid>
    </Grid>

    <Grid component="ul" sx={{ listStyle: 'none', p: 0, m: 0 }} size={12}>
      {section.items.map(item => (
        <Box component="li" key={item.href || item.label} sx={{ mb: { md: 0, lg: 0.5, xl: 1 } }}>
          <Typography
            variant="body2"
            component={Link}
            href={item.href}
            target="_blank"
            sx={{
              color: 'white',
              textDecoration: 'none',
              '&:hover': { textDecoration: 'underline' },
            }}
          >
            {translate(item.label)}
          </Typography>
        </Box>
      ))}
    </Grid>
  </Grid>
);

export const MobileView = ({ section }: { section: FooterItem }) => {
  const [expanded, setExpanded] = useState(false);

  return (
    <Accordion
      expanded={expanded}
      onChange={() => setExpanded(!expanded)}
      sx={{
        backgroundColor: 'transparent',
        boxShadow: 'none',
        width: '100%',
      }}
    >
      <AccordionSummary
        expandIcon={
          <Box
            sx={{
              width: 30,
              height: 30,
              backgroundColor: 'black',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <ExpandMoreIcon sx={{ color: 'white' }} /> {/* Ícono en blanco */}
          </Box>
        }
        sx={{ px: 2, backgroundColor: '#4f4fd9', pb: 0 }}
      >
        <Typography
          variant="subtitle1"
          sx={{
            color: 'white',
            fontWeight: 800,
            textDecoration: { xs: expanded ? 'underline' : 'none', md: 'none' },
            textUnderlineOffset: '16px',
          }}
        >
          {translate(section.title)}
        </Typography>
      </AccordionSummary>
      <AccordionDetails sx={{ px: 2, backgroundColor: '#4f4fd9' }}>
        <Box component="ul" sx={{ listStyle: 'none', p: 0, m: 0 }}>
          {section.items.map(item => (
            <Box component="li" key={item.href || item.label}>
              <Typography
                variant="body2"
                component={Link}
                href={item.href}
                target="_blank"
                sx={{
                  color: 'white',
                  textDecoration: 'none',
                  '&:hover': { textDecoration: 'underline' },
                }}
              >
                {translate(item.label)}
              </Typography>
            </Box>
          ))}
        </Box>
      </AccordionDetails>
    </Accordion>
  );
};
