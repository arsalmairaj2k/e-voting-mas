import React from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Box,
  IconButton,
  Menu,
  MenuItem,
} from '@mui/material';
import {
  HowToVote,
  Menu as MenuIcon,
  AdminPanelSettings,
  BarChart,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';

const Navbar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [anchorEl, setAnchorEl] = React.useState(null);

  const handleMenuOpen = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleNavigation = (path) => {
    navigate(path);
    handleMenuClose();
  };

  const isActive = (path) => location.pathname === path;

  return (
    <AppBar position="static" elevation={2}>
      <Toolbar>
        <IconButton
          edge="start"
          color="inherit"
          aria-label="menu"
          onClick={() => navigate('/')}
          sx={{ mr: 2 }}
        >
          <HowToVote />
        </IconButton>
        
        <Typography
          variant="h6"
          component="div"
          sx={{ flexGrow: 1, cursor: 'pointer' }}
          onClick={() => navigate('/')}
        >
          E-Voting System
        </Typography>

        {/* Desktop Navigation */}
        <Box sx={{ display: { xs: 'none', md: 'flex' }, gap: 1 }}>
          <Button
            color="inherit"
            onClick={() => navigate('/')}
            sx={{
              backgroundColor: isActive('/') ? 'rgba(255,255,255,0.1)' : 'transparent',
            }}
          >
            Home
          </Button>
          <Button
            color="inherit"
            onClick={() => navigate('/register')}
            sx={{
              backgroundColor: isActive('/register') ? 'rgba(255,255,255,0.1)' : 'transparent',
            }}
          >
            Register to Vote
          </Button>
          <Button
            color="inherit"
            onClick={() => navigate('/admin')}
            startIcon={<AdminPanelSettings />}
            sx={{
              backgroundColor: isActive('/admin') ? 'rgba(255,255,255,0.1)' : 'transparent',
            }}
          >
            Admin
          </Button>
          <Button
            color="inherit"
            onClick={() => navigate('/crewai')}
            startIcon={<BarChart />}
            sx={{
              backgroundColor: isActive('/crewai') ? 'rgba(255,255,255,0.1)' : 'transparent',
            }}
          >
            CrewAI
          </Button>
          <Button
            color="inherit"
            onClick={() => navigate('/about')}
            sx={{
              backgroundColor: isActive('/about') ? 'rgba(255,255,255,0.1)' : 'transparent',
            }}
          >
            About
          </Button>
        </Box>

        {/* Mobile Navigation */}
        <Box sx={{ display: { xs: 'flex', md: 'none' } }}>
          <IconButton
            color="inherit"
            aria-label="menu"
            onClick={handleMenuOpen}
          >
            <MenuIcon />
          </IconButton>
          <Menu
            anchorEl={anchorEl}
            open={Boolean(anchorEl)}
            onClose={handleMenuClose}
            anchorOrigin={{
              vertical: 'bottom',
              horizontal: 'right',
            }}
            transformOrigin={{
              vertical: 'top',
              horizontal: 'right',
            }}
          >
            <MenuItem onClick={() => handleNavigation('/')}>
              Home
            </MenuItem>
            <MenuItem onClick={() => handleNavigation('/register')}>
              Register to Vote
            </MenuItem>
            <MenuItem onClick={() => handleNavigation('/admin')}>
              <AdminPanelSettings sx={{ mr: 1 }} />
              Admin Dashboard
            </MenuItem>
            <MenuItem onClick={() => handleNavigation('/about')}>
              About
            </MenuItem>
          </Menu>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar;
