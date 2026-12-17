import './header.scss';

import { LoadingBar } from 'react-redux-loading-bar';

import { Brand } from 'app/shared/layout/header/header-components';

import AppBar from '@mui/material/AppBar';
import Box from '@mui/material/Box';
import Toolbar from '@mui/material/Toolbar';
import IconButton from '@mui/material/IconButton';
import MenuIcon from '@mui/icons-material/Menu';
import Container from '@mui/material/Container';
import SideMenu from 'app/shared/layout/menus/side-menu';
import { toggleOpen } from 'app/shared/layout/menus/menu.reducer';
import { useAppDispatch, useAppSelector } from 'app/config/store';

export const paddingTop = '90px';

const Header = () => {
  const dispatch = useAppDispatch();

  const temporary = useAppSelector(state => state.menu.temporary);

  return (
    <div id="app-header">
      <LoadingBar className="loading-bar" />
      <SideMenu />
      <AppBar
        className="navbar"
        position="fixed"
        variant="outlined"
        elevation={0}
        sx={theme => ({
          border: 'none',
          zIndex: theme.zIndex.drawer + 1,
          boxShadow: 'none',
          display: { xs: 'flex', md: temporary ? 'flex' : 'none' },
          justifyContent: 'center',
          height: paddingTop,
          backgroundColor: 'black.main',
        })}
      >
        <Container sx={{ paddingX: 3 }}>
          <Toolbar disableGutters>
            <Box>
              <IconButton size="large" edge="start" color="inherit" aria-label="menu" onClick={() => dispatch(toggleOpen())}>
                <MenuIcon sx={{ fontSize: '24px' }} />
              </IconButton>
            </Box>
            <Box sx={{ display: 'flex', justifyContent: 'right', flexGrow: 1 }}>
              <Brand />
            </Box>
          </Toolbar>
        </Container>
      </AppBar>
    </div>
  );
};

export default Header;
