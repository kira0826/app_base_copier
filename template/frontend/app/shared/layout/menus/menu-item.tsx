import React, { useEffect, useState } from 'react';
import { INode } from 'app/shared/util/menu-utils';
import Box from '@mui/material/Box';
import Collapse from '@mui/material/Collapse';
import List from '@mui/material/List';
import ListItem from '@mui/material/ListItem';
import ListItemButton from '@mui/material/ListItemButton';
import ListItemIcon from '@mui/material/ListItemIcon';
import ListItemText, { listItemTextClasses } from '@mui/material/ListItemText';
import { ExpandMoreIcon } from 'app/shared/util/icons-loader';
import { useTheme, Theme } from '@mui/material/styles';
import { Link } from 'react-router';
import { translate } from 'app/shared/i18n';
import { useAppDispatch } from 'app/config/store';
import { setOpen } from 'app/shared/layout/menus/menu.reducer';
import { hoverStyles } from 'app/shared/util/hover-utils';

export const itemHeight = '54px';

export interface IMenuItem {
  dense?: boolean;
  node: INode;
  paddingLeft?: number;
  paddingIncrement?: number;
  menuColors?: boolean;
}

const computeColors = (node: INode, menuColors: boolean, theme: Theme) => {
  if (menuColors) {
    return {
      bgColor: node.isSelected ? (theme.palette as any).yellow.main : (theme.palette as any).black.main,
      hoverBgColor: node.isSelected ? (theme.palette as any).yellow.dark : (theme.palette as any).black.dark,
      color: node.isSelected ? theme.palette.common.black : theme.palette.common.white,
    };
  }
  return {
    bgColor: (node.isSelected ? node.selectedBgColor : node.defaultBgColor) || '',
    hoverBgColor: (node.isSelected ? node.selectedHoverBgColor : node.defaultHoverBgColor) || '',
    color: (node.isSelected ? node.selectedColor : node.defaultColor) || theme.palette.text.primary,
  };
};

const resolveClickHandler = (node: INode, dispatch: ReturnType<typeof useAppDispatch>): (() => void) | undefined => {
  if (node.items) return undefined;
  if (node.to) return () => dispatch(setOpen(false));
  return node.onClick;
};

export const MenuItem = ({ dense, node, paddingLeft = 0, paddingIncrement = 6.5, menuColors = false }: IMenuItem): React.JSX.Element => {
  const primaryFontSize = node.primaryFontSize || '20px';
  const height = node.height || itemHeight;

  const dispatch = useAppDispatch();
  const theme: Theme = useTheme();

  const { bgColor, hoverBgColor, color } = computeColors(node, menuColors, theme);
  const [openFolder, setOpenFolder] = useState<boolean>(node.open || false);

  // A folder that becomes open from outside (e.g. the route changed to one of its entries) opens here too; it never closes by itself
  useEffect(() => {
    if (node.open) setOpenFolder(true);
  }, [node.open]);

  const onClickHandler = resolveClickHandler(node, dispatch);

  const onlistItemButtonClick = (): void => {
    if (node.items) setOpenFolder(!openFolder);
  };

  return (
    <List dense={dense} disablePadding sx={{ width: '100%' }}>
      <ListItem
        key={node.id}
        component={node.items || node.onClick ? 'div' : Link}
        to={node.to}
        target={node.to?.startsWith('http') ? '_blank' : undefined}
        onClick={onClickHandler}
        disablePadding
        className="item"
        sx={{ height, overflow: 'hidden' }}
      >
        <ListItemButton
          data-cy={node.dataCy}
          onClick={onlistItemButtonClick}
          sx={{
            paddingLeft: 3 + paddingLeft,
            paddingRight: 3,
            color: color + ' !important',
            ...hoverStyles({ bgColor: bgColor + ' !important', hoverBgColor: hoverBgColor + ' !important' }),
            transition: theme.transitions.create(['color', 'background-color'], {
              easing: theme.transitions.easing.sharp,
              duration: theme.transitions.duration.shortest,
            }),
          }}
        >
          {node.Icon && (
            <ListItemIcon sx={{ color: 'inherit' }}>
              <node.Icon fontSize="large" />
            </ListItemIcon>
          )}
          <ListItemText
            primary={node.name ? node.name : translate(node.translateKey || '')}
            secondary={node.secondaryText}
            sx={{
              color: 'inherit',
              lineHeight: node.secondaryText ? '1.25' : '1.5',
              [`& .${listItemTextClasses.primary}`]: {
                fontSize: primaryFontSize,
              },
              [`& .${listItemTextClasses.secondary}`]: {
                fontSize: '15px',
              },
              [`& .${listItemTextClasses.primary}, & .${listItemTextClasses.secondary}`]: {
                color: 'inherit',
                lineHeight: 'inherit',
                whiteSpace: 'nowrap',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
              },
            }}
          />
          {node.EndIcon && <node.EndIcon />}
          {node.items && (
            <ExpandMoreIcon sx={{ ml: 2, color, transform: openFolder ? 'rotate(180deg)' : '', transition: 'transform 0.3s' }} />
          )}
        </ListItemButton>
      </ListItem>
      {Boolean(node.items?.length) && (
        <Collapse in={openFolder} timeout="auto">
          {/* The grid lets the list take the height of its content, however deep the open folders go, and still animate to 0 */}
          <Box className="sub-list" sx={{ display: 'grid', gridTemplateRows: '1fr' }}>
            <List disablePadding sx={{ overflow: 'hidden', minHeight: 0 }}>
              {node.items?.map((item: INode) => (
                <MenuItem
                  key={item.id}
                  dense={dense}
                  node={item}
                  paddingLeft={paddingLeft + paddingIncrement}
                  paddingIncrement={paddingIncrement}
                  menuColors={menuColors}
                />
              ))}
            </List>
          </Box>
        </Collapse>
      )}
    </List>
  );
};

export default MenuItem;
