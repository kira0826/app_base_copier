import Box from '@mui/material/Box';
import CircularProgress from '@mui/material/CircularProgress';
import Grid from '@mui/material/Grid';
import { SvgIconProps } from '@mui/material/SvgIcon';

const Spinner = ({ Icon }: { Icon: (props: SvgIconProps) => React.JSX.Element }) => {
  return (
    <Grid container sx={{ justifyContent: 'center', my: 2 }}>
      <Box sx={{ position: 'relative', display: 'inline-flex' }}>
        <CircularProgress
          size={60}
          sx={{
            color: 'secondary.main',
          }}
        />
        <Box
          sx={{
            top: 0,
            left: 0,
            bottom: 0,
            right: 0,
            position: 'absolute',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Icon sx={{ color: 'primary.main', fontSize: '1.75rem' }} />
        </Box>
      </Box>
    </Grid>
  );
};

export default Spinner;
