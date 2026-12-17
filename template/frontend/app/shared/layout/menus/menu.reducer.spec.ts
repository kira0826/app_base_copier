import menu, { reset, setOpen, toggleOpen, setTemporary } from './menu.reducer';

describe('Menu reducer tests', () => {
  const initialState = {
    open: true,
    temporary: false,
  };

  it('should return the initial state', () => {
    expect(menu(undefined, { type: '' })).toEqual(initialState);
  });

  it('should reset state', () => {
    const state = { open: false, temporary: true };
    expect(menu(state, reset())).toEqual(initialState);
  });

  it('should set open state', () => {
    expect(menu(initialState, setOpen(false))).toEqual({
      open: false,
      temporary: false,
    });
  });

  it('should toggle open state', () => {
    expect(menu(initialState, toggleOpen())).toEqual({
      open: false,
      temporary: false,
    });
    expect(menu({ open: false, temporary: false }, toggleOpen())).toEqual({
      open: true,
      temporary: false,
    });
  });

  it('should set temporary state', () => {
    expect(menu(initialState, setTemporary(true))).toEqual({
      open: false,
      temporary: true,
    });
    expect(menu({ open: false, temporary: true }, setTemporary(true))).toEqual({
      open: false,
      temporary: true,
    });
  });
});
