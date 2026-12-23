import axios from 'axios';
import { createAsyncThunk, createSlice, isPending, isRejected } from '@reduxjs/toolkit';

import { serializeAxiosError } from 'app/shared/reducers/reducer.utils';

const initialState = {
  loading: false,
  errorMessage: null as string | null,
  // One entry per check of django-health-check: "OK" or the reason it failed.
  health: {} as Record<string, string>,
};

export type AdministrationState = Readonly<typeof initialState>;

// Actions

// The endpoint answers 500 with the same JSON when a check fails: that is a result to show, not a failed request.
export const getSystemHealth = createAsyncThunk(
  'administration/fetch_health',
  async () =>
    axios.get<Record<string, string>>('management/health', {
      headers: { Accept: 'application/json' },
      validateStatus: status => status === 200 || status === 500,
    }),
  { serializeError: serializeAxiosError },
);

export const AdministrationSlice = createSlice({
  name: 'administration',
  initialState,
  reducers: {},
  extraReducers(builder) {
    builder
      .addCase(getSystemHealth.fulfilled, (state, action) => {
        state.loading = false;
        state.health = action.payload.data;
      })
      .addMatcher(isPending(getSystemHealth), state => {
        state.errorMessage = null;
        state.loading = true;
      })
      .addMatcher(isRejected(getSystemHealth), (state, action) => {
        state.errorMessage = action.error.message ?? null;
        state.loading = false;
      });
  },
});

// Reducer
export default AdministrationSlice.reducer;
