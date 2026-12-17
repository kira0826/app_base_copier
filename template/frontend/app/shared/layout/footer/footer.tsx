import Box from '@mui/material/Box';
import Grid from '@mui/material/Grid';
import IconButton from '@mui/material/IconButton';
import Link from '@mui/material/Link';
import SvgIcon from '@mui/material/SvgIcon';
import Typography from '@mui/material/Typography';
import useMediaQuery from '@mui/material/useMediaQuery';
import { useTheme } from '@mui/material/styles';
import { FOOTER_SECTIONS, footerData, icesiInfo, iconsList } from 'app/shared/util/footer-utils';
import { DesktopView, MobileView } from 'app/shared/layout/footer/footer-components';
import { translate } from 'app/shared/i18n';

export default function Footer() {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  return (
    <Grid
      container
      sx={{
        display: 'flex',
        flexDirection: { xs: 'column-reverse', md: 'row' },
        rowGap: 2,
        px: { xs: 2, md: 3, lg: 9 },
        py: { xs: 2, md: 8, lg: 12 },
        backgroundColor: 'primary.main',
        position: 'sticky',
      }}
    >
      <Grid container size={{ xs: 12, md: 5, xl: 4 }}>
        <Grid size={12}>
          <Grid container sx={{ justifyContent: 'center' }} size={12}>
            <img src={'content/images/logo-icesi.svg'} alt="logo" style={{ height: '70px' }} />
          </Grid>
          <Grid container spacing={0} size={12} sx={{ justifyContent: 'center', mt: 2 }}>
            {icesiInfo.map(({ label, href }) => (
              <Grid key={label} size={12}>
                <Typography
                  variant="body2"
                  align="center"
                  component={href ? Link : 'p'}
                  href={href}
                  target={href?.startsWith('http') ? '_blank' : undefined}
                  rel={href?.startsWith('http') ? 'noopener noreferrer' : undefined}
                  sx={{
                    color: 'white',
                    display: 'block',
                    textDecoration: 'none',
                    '&:hover': href ? { textDecoration: 'underline' } : undefined,
                  }}
                >
                  {translate(label)}
                </Typography>
              </Grid>
            ))}
          </Grid>
          <Grid size={12} sx={{ mt: 2, containerType: 'inline-size' }}>
            <Box
              sx={{
                display: 'flex',
                flexWrap: 'wrap',
                justifyContent: 'center',
                mx: 'auto',
                '@container (width < 352px)': { maxWidth: 176 },
              }}
            >
              {iconsList.map(icon => (
                <IconButton key={icon.link} aria-label={icon.icon} onClick={() => window.open(icon.link)} sx={{ p: { xs: 0.25, lg: 0.5 } }}>
                  <SvgIcon sx={{ fontSize: 40 }}>{icon.svg}</SvgIcon>
                </IconButton>
              ))}
            </Box>
          </Grid>
        </Grid>
      </Grid>
      <Grid container spacing={{ xs: 1, md: 3 }} size={{ xs: 12, md: 7, xl: 8 }}>
        <Grid container size={{ xs: 12, md: 4, xl: 4 }}>
          {isMobile ? (
            <MobileView section={footerData[FOOTER_SECTIONS.FACULTADES]} />
          ) : (
            <DesktopView section={footerData[FOOTER_SECTIONS.FACULTADES]} />
          )}
        </Grid>
        <Grid container size={{ xs: 12, md: 4, xl: 4 }}>
          {isMobile ? (
            <MobileView section={footerData[FOOTER_SECTIONS.INVESTIGACION]} />
          ) : (
            <DesktopView section={footerData[FOOTER_SECTIONS.INVESTIGACION]} />
          )}
        </Grid>

        <Grid container spacing={{ xs: 1, md: 3 }} size={{ xs: 12, md: 4, xl: 4 }}>
          {isMobile ? (
            <>
              <Grid container size={12}>
                <MobileView section={footerData[FOOTER_SECTIONS.POLITICAS]} />
              </Grid>
              <Grid container size={12}>
                <MobileView section={footerData[FOOTER_SECTIONS.CONTACTO]} />
              </Grid>
            </>
          ) : (
            <Grid container size={12}>
              <DesktopView section={footerData[FOOTER_SECTIONS.POLITICAS]} />
              <DesktopView section={footerData[FOOTER_SECTIONS.CONTACTO]} />
            </Grid>
          )}
        </Grid>
      </Grid>
    </Grid>
  );
}
