import axios from 'axios';
import sinon from 'sinon';

import setupAxiosInterceptors from './axios-interceptor';

describe('Axios Interceptor', () => {
  describe('setupAxiosInterceptors', () => {
    const client = axios;
    const onUnauthenticated = sinon.spy();
    setupAxiosInterceptors(onUnauthenticated);

    it('onRequestSuccess is called on fulfilled request', () => {
      expect((client.interceptors.request as any).handlers[0].fulfilled({ data: 'foo', url: '/test' })).toMatchObject({
        data: 'foo',
      });
    });
    it('onResponseSuccess is called on fulfilled response', () => {
      expect((client.interceptors.response as any).handlers[0].fulfilled({ data: 'foo' })).toEqual({ data: 'foo' });
    });
    it('onResponseError is called on rejected response', async () => {
      const rejectError = {
        response: {
          statusText: 'NotFound',
          status: 401,
          data: { message: 'Page not found' },
        },
      };
      await expect((client.interceptors.response as any).handlers[0].rejected(rejectError)).rejects.toEqual(rejectError);
      expect(onUnauthenticated.calledOnce).toBe(true);
    });
    it('onResponseError notifies unauthenticated when the status is on the error itself', async () => {
      onUnauthenticated.resetHistory();
      const rejectError = { status: 401, message: 'Unauthorized' };

      await expect((client.interceptors.response as any).handlers[0].rejected(rejectError)).rejects.toEqual(rejectError);
      expect(onUnauthenticated.calledOnce).toBe(true);
    });

    it('onResponseError does not notify unauthenticated for other statuses', async () => {
      onUnauthenticated.resetHistory();
      const rejectError = { response: { status: 500, data: { message: 'Server error' } } };

      await expect((client.interceptors.response as any).handlers[0].rejected(rejectError)).rejects.toEqual(rejectError);
      expect(onUnauthenticated.called).toBe(false);
    });

    it('onResponseError does not notify unauthenticated when there is no response', async () => {
      onUnauthenticated.resetHistory();
      const rejectError = { message: 'Network Error' };

      await expect((client.interceptors.response as any).handlers[0].rejected(rejectError)).rejects.toEqual(rejectError);
      expect(onUnauthenticated.called).toBe(false);
    });
  });
});
