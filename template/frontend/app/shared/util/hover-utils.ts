import { Theme } from '@mui/material/styles';

interface HoverStylesProps {
  bgColor?: string;
  hoverBgColor?: string;
  border?: boolean;
  important?: boolean;
  selector?: string;
}

export const hoverStyles = ({ bgColor, hoverBgColor, border = false, important = false, selector }: HoverStylesProps = {}) => {
  const importantSuffix = important ? ' !important' : '';

  const backgroundColor = (theme: Theme) => (bgColor || theme.palette.background.paper) + importantSuffix;
  const hoverBackgroundColor = (theme: Theme) => (hoverBgColor || theme.palette.action.hover) + importantSuffix;

  const baseStyles = (color: string) => ({
    backgroundColor: color,
    ...(border && { borderColor: color }),
  });

  return {
    [selector ?? '&']: (theme: Theme) => baseStyles(backgroundColor(theme)),
    [selector ? `:has(${selector})` : `:not(:has(${selector}))`]: {
      '@media (pointer: fine)': (theme: Theme) => ({
        [selector ? ':hover ' + selector : '&:hover']: baseStyles(hoverBackgroundColor(theme)),
      }),
      '@media (pointer: coarse)': (theme: Theme) => ({
        [selector ? ':active ' + selector : '&:active']: baseStyles(hoverBackgroundColor(theme)),
      }),
    },
  };
};
