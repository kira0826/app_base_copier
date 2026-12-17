import Box from '@mui/material/Box';
import { styled } from '@mui/material/styles';
import { Link } from 'react-router';

const StyledBox = styled(Box)(({ theme }) => ({
  transition: theme.transitions.create('width', {
    easing: theme.transitions.easing.sharp,
    duration: theme.transitions.duration.standard,
  }),
}));

export const BrandIcon = ({ type, ...props }) => (
  <StyledBox className="brand-icon" {...props} sx={{ display: 'flex', justifyContent: 'center', ...props.sx }}>
    <Box sx={{ display: 'flex', justifyContent: 'left', overflow: 'hidden', height: '100%' }}>
      <img src={`content/images/${type}-icesi${props.color ? '-color' : ''}.svg`} alt="Logo" style={{ height: '100%' }} />
    </Box>
  </StyledBox>
);

export const Brand = ({ height = 48 }) => (
  <Link to="/" className="brand-logo" style={{ height }}>
    <BrandIcon type="logo" style={{ height, width: 'fit-content' }} />
  </Link>
);
