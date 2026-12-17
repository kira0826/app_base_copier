import Avatar from '@mui/material/Avatar';
import Box from '@mui/material/Box';
import Drawer, { drawerClasses } from '@mui/material/Drawer';
import Typography from '@mui/material/Typography';

import { useAppDispatch, useAppSelector } from 'app/config/store';
import { BrandIcon } from 'app/shared/layout/header/header-components';
import AdminMenu from 'app/shared/layout/menus/admin';
import ThemeMenu from 'app/shared/layout/menus/theme';
import LocaleMenu from 'app/shared/layout/menus/locale';
import { HomeItem, LogoutItem } from 'app/shared/layout/menus/menu-components';
import { styled, Theme } from '@mui/material/styles';
import { paddingTop } from 'app/shared/layout/header/header';
import { hasAnyAuthority } from 'app/shared/auth/private-route';
import { AUTHORITIES } from 'app/config/constants';
import { toggleOpen } from 'app/shared/layout/menus/menu.reducer';
import { itemHeight } from 'app/shared/layout/menus/menu-item';
import { EntitiesMenu } from 'app/shared/layout/menus/entities';

const collapseWidth = 84;
const expandedWidth = 250;

const StyledDrawer = styled(Drawer)(({ theme }) => ({
  flexShrink: 0,
  overflowX: 'hidden',
  transition: theme.transitions.create('width', {
    easing: theme.transitions.easing.sharp,
    duration: theme.transitions.duration.standard,
  }),
  [`& .${drawerClasses.paper}`]: {
    ':hover': {
      width: expandedWidth,
      ['.brand-icon']: {
        width: expandedWidth,
      },
      ['.user-info']: {
        width: expandedWidth - 3 * 8 * 2,
      },
    },
    ['.sub-list']: {
      transition: theme.transitions.create('grid-template-rows', {
        easing: theme.transitions.easing.sharp,
        duration: theme.transitions.duration.standard,
      }),
    },
    overflowX: 'hidden',
    transition: theme.transitions.create('width', {
      easing: theme.transitions.easing.sharp,
      duration: theme.transitions.duration.standard,
    }),
  },
}));

const StyledBox = styled(Box)(({ theme }) => ({
  transition: theme.transitions.create('width', {
    easing: theme.transitions.easing.sharp,
    duration: theme.transitions.duration.standard,
  }),
}));

export default function SideMenu() {
  const dispatch = useAppDispatch();

  const open = useAppSelector(state => state.menu.open);
  const temporary = useAppSelector(state => state.menu.temporary);

  const photo = useAppSelector(state => state.authentication.account?.photo);
  const fullName = useAppSelector(state => state.authentication.account?.fullName);

  const isAdmin = useAppSelector(state => hasAnyAuthority(state.authentication.account?.authorities, [AUTHORITIES.ADMIN]));

  return (
    <StyledDrawer
      data-cy="sideMenu"
      variant={temporary ? 'temporary' : 'permanent'}
      open={open}
      slotProps={{ paper: { variant: 'outlined', elevation: 0 } }}
      onClose={() => dispatch(toggleOpen())}
      sx={{
        ':hover': {
          width: expandedWidth,
        },
        width: temporary ? expandedWidth : collapseWidth,
        height: '100%',
        justifyContent: 'center',
        [`& .${drawerClasses.paper}`]: {
          width: temporary ? expandedWidth : collapseWidth,
          maxHeight: temporary ? `calc(100% - ${paddingTop})` : '100%',
          backgroundColor: 'black.main',
          marginTop: temporary ? paddingTop : 0,
          paddingY: 5,
          border: 'none',
          gap: 5,
          ...(!temporary && {
            ':not(:hover)': {
              ['.sub-list']: {
                gridTemplateRows: '0fr',
              },
            },
          }),
        },
      }}
    >
      <BrandIcon
        type={'logo'}
        sx={{
          display: { xs: 'none', md: temporary ? 'none' : 'flex' },
          minHeight: 48,
          maxHeight: 48,
          width: 48,
          alignSelf: 'center',
          overflow: 'hidden',
        }}
      />
      <StyledBox
        className="user-info"
        sx={{
          display: 'flex',
          flexDirection: 'row',
          justifyContent: 'left',
          alignItems: 'center',
          gap: 1.5,
          width: temporary ? expandedWidth - 3 * 8 * 2 : 50,
          alignSelf: 'center',
        }}
      >
        <Avatar alt={fullName} src={photo && `data:image;base64,${photo}`} sx={{ width: 50, height: 50 }} />

        <Typography
          variant="body2"
          sx={{
            color: 'white',
            fontSize: '20px',
            textTransform: 'capitalize',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
          }}
        >
          {fullName?.toLowerCase()}
        </Typography>
      </StyledBox>
      <Box
        sx={{
          overflowX: 'hidden',
          overflowY: 'auto',
          minHeight: `calc(${itemHeight} * 2)`,
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          marginBottom: -5,
          '@-moz-document url-prefix()': {
            scrollbarColor: (theme: Theme) => `${theme.palette.yellow.main} ${theme.palette.background.default}`,
          },
          '@media (hover: hover)': {
            '::-webkit-scrollbar-thumb': {
              backgroundColor: 'yellow.main',
            },
            '::-webkit-scrollbar-thumb:hover': {
              backgroundColor: 'yellow.dark',
            },
          },
        }}
      >
        <Box sx={{ flexGrow: 1 }}>
          <HomeItem />
          <EntitiesMenu />
        </Box>
        {isAdmin && <AdminMenu />}
        <ThemeMenu />
        <LocaleMenu />
      </Box>
      <Box>
        <LogoutItem />
      </Box>
    </StyledDrawer>
  );
}
