import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface MenuState {
  open: boolean;
  temporary: boolean;
}

const initialState: MenuState = {
  open: true,
  temporary: false,
};

export const MenuSlice = createSlice({
  name: 'menu',
  initialState,
  reducers: {
    reset() {
      return initialState;
    },
    setOpen(state: MenuState, action: PayloadAction<boolean>) {
      return {
        ...state,
        open: action.payload,
      };
    },
    toggleOpen(state: MenuState) {
      return {
        ...state,
        open: !state.open,
      };
    },
    setTemporary(state: MenuState, action: PayloadAction<boolean>) {
      return {
        ...state,
        open: action.payload === state.temporary ? state.open : false,
        temporary: action.payload,
      };
    },
  },
});

export const { reset, toggleOpen, setOpen, setTemporary } = MenuSlice.actions;

export default MenuSlice.reducer;
