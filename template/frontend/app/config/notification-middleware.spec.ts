import { applyMiddleware, createStore } from 'redux';
import * as toastify from 'react-toastify'; // synthetic default import doesn't work here due to mocking.
import sinon from 'sinon';
import { registerTranslations, resetTranslations, setCurrentLocale } from 'app/shared/i18n';

import notificationMiddleware from './notification-middleware';

describe('Notification Middleware', () => {
  let store;

  const SUCCESS_TYPE = 'SUCCESS/fulfilled';
  const ERROR_TYPE = 'ERROR/rejected';

  // Default action for use in local tests
  const DEFAULT = {
    type: SUCCESS_TYPE,
    payload: 'foo',
  };
  const HEADER_SUCCESS = {
    type: SUCCESS_TYPE,
    payload: {
      status: 201,
      statusText: 'Created',
      headers: { 'app-alert': 'foo.created', 'app-params': 'foo' },
    },
  };

  const DEFAULT_ERROR = {
    type: ERROR_TYPE,
    error: new Error('foo'),
  };
  const VALIDATION_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        data: {
          type: 'urn:problem-type:problem-with-message',
          title: 'Method argument not valid',
          status: 400,
          path: '/api/foos',
          message: 'error.validation',
          fieldErrors: [{ objectName: 'foos', field: 'minField', message: 'Min' }],
        },
        status: 400,
        statusText: 'Bad Request',
        headers: { expires: '0' },
      },
    },
  };
  const HEADER_ERRORS = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        status: 400,
        statusText: 'Bad Request',
        headers: { 'app-error': 'foo.creation', 'app-params': 'foo' },
      },
    },
  };
  const NOT_FOUND_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        data: {
          status: 404,
          message: 'Not found',
        },
        status: 404,
      },
    },
  };
  const NO_SERVER_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        status: 0,
      },
    },
  };
  const GENERIC_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        data: {
          message: 'Error',
        },
      },
    },
  };
  const LOGIN_REJECTED_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        data: '',
        config: {
          url: 'api/authenticate',
        },
        status: 401,
      },
    },
  };

  const TITLE_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        data: {
          title: 'Incorrect password',
          status: 400,
          type: 'urn:problem-type:invalid-password',
        },
        status: 400,
      },
    },
  };

  const STRING_DATA_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        data: 'Incorrect password string',
        status: 400,
      },
    },
  };

  const UNKNOWN_400_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
      response: {
        status: 400,
      },
    },
  };

  const UNKNOWN_ERROR = {
    type: ERROR_TYPE,
    error: {
      isAxiosError: true,
    },
  };

  const makeStore = () => applyMiddleware(notificationMiddleware)(createStore)(() => null);

  beforeAll(() => {
    registerTranslations('es', {});
  });

  beforeEach(() => {
    store = makeStore();
    sinon.spy(toastify.toast, 'error');
    sinon.spy(toastify.toast, 'success');
  });

  afterEach(() => {
    (toastify.toast as any).error.restore();
    (toastify.toast as any).success.restore();
  });

  it('should not trigger a toast message but should return action', () => {
    expect(store.dispatch(DEFAULT).payload).toEqual('foo');
    expect((toastify.toast as any).error.called).toEqual(false);
    expect((toastify.toast as any).success.called).toEqual(false);
  });

  it('should trigger a success toast message for header alerts', () => {
    expect(store.dispatch(HEADER_SUCCESS).payload.status).toEqual(201);
    const toastMsg = (toastify.toast as any).success.getCall(0).args[0];
    expect(toastMsg).toContain('foo.created');
  });

  it('should trigger an error toast message and return error', () => {
    expect(store.dispatch(DEFAULT_ERROR).error.message).toEqual('foo');
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toEqual('foo');
  });

  it('should trigger an error toast message and return error for generic message', () => {
    expect(store.dispatch(GENERIC_ERROR).error.response.data.message).toEqual('Error');
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('Error');
  });

  it('should trigger an error toast message with the field errors of a 400 validation response', () => {
    expect(store.dispatch(VALIDATION_ERROR).error.response.data.message).toEqual('error.validation');
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('error.Size');
  });

  it('should trigger an error toast message and return error for 404 response code', () => {
    expect(store.dispatch(NOT_FOUND_ERROR).error.response.data.message).toEqual('Not found');
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('error.url.not.found');
  });

  it('should trigger an error toast message and return error for 0 response code', () => {
    expect(store.dispatch(NO_SERVER_ERROR).error.response.status).toEqual(0);
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('error.server.not.reachable');
  });

  it('should trigger an error toast message and return error for headers containing errors', () => {
    expect(store.dispatch(HEADER_ERRORS).error.response.status).toEqual(400);
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('foo.creation');
  });

  it('should not trigger an error toast message and return error for 401 response code', () => {
    expect(store.dispatch(LOGIN_REJECTED_ERROR).error.response.status).toEqual(401);
    expect((toastify.toast as any).error.called).toEqual(false);
    expect((toastify.toast as any).success.called).toEqual(false);
  });

  it('should trigger an error toast message with the title of a 400 response', () => {
    expect(store.dispatch(TITLE_ERROR).error.response.status).toEqual(400);
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('Incorrect password');
  });

  it('should trigger an error toast message and return error for string in data', () => {
    expect(store.dispatch(STRING_DATA_ERROR).error.response.status).toEqual(400);
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('Incorrect password string');
  });

  it('should trigger an error toast message and return error for unknown 400 error', () => {
    expect(store.dispatch(UNKNOWN_400_ERROR).error.response.status).toEqual(400);
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('Unknown error!');
  });

  it('should trigger an error toast message and return error for unknown error', () => {
    expect(store.dispatch(UNKNOWN_ERROR).error.isAxiosError).toEqual(true);
    const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
    expect(toastMsg).toContain('Unknown error!');
  });

  it('should not trigger a success toast message when the response headers have no alert', () => {
    store.dispatch({ type: SUCCESS_TYPE, payload: { status: 200, headers: { expires: '0' } } });
    expect((toastify.toast as any).success.called).toEqual(false);
  });

  it('should trigger a success toast message with the interpolated json params', () => {
    store.dispatch({
      type: SUCCESS_TYPE,
      payload: { status: 201, headers: { 'app-alert': 'foo.created', 'app-params': encodeURIComponent('{"entityName":"foo"}') } },
    });
    expect((toastify.toast as any).success.getCall(0).args[0]).toContain('foo.created');
  });

  it('should trigger an error toast message for a problem with message and no field errors', () => {
    store.dispatch({
      type: ERROR_TYPE,
      error: {
        isAxiosError: true,
        response: {
          status: 500,
          data: { type: 'urn:problem-type:problem-with-message', status: 500, message: 'error.http.500', detail: 'Boom' },
        },
      },
    });
    expect((toastify.toast as any).error.getCall(0).args[0]).toContain('error.http.500');
  });

  it('should trigger an error toast message for header errors with json params', () => {
    store.dispatch({
      type: ERROR_TYPE,
      error: {
        isAxiosError: true,
        response: { status: 400, headers: { 'app-error': 'foo.creation', 'app-params': '{"entityName":"foo"}' } },
      },
    });
    expect((toastify.toast as any).error.getCall(0).args[0]).toContain('foo.creation');
  });

  it('should trigger an error toast message for header errors without params', () => {
    store.dispatch({
      type: ERROR_TYPE,
      error: { isAxiosError: true, response: { status: 400, headers: { 'app-error': 'foo.creation' } } },
    });
    expect((toastify.toast as any).error.getCall(0).args[0]).toContain('foo.creation');
  });

  it('should trigger an error toast message when the network is down', () => {
    store.dispatch({ type: ERROR_TYPE, error: { isAxiosError: true, message: 'Network Error' } });
    expect((toastify.toast as any).error.getCall(0).args[0]).toContain('error.network');
  });

  it('should not trigger a toast message when the session check fails', () => {
    store.dispatch({ type: ERROR_TYPE, error: { isAxiosError: true, config: { url: 'api/account', method: 'get' } } });
    expect((toastify.toast as any).error.called).toEqual(false);
  });

  it('should trigger an error toast message with the message of an axios error without response', () => {
    store.dispatch({ type: ERROR_TYPE, error: { isAxiosError: true, message: 'Request aborted' } });
    expect((toastify.toast as any).error.getCall(0).args[0]).toEqual('Request aborted');
  });

  it('should trigger an unknown error toast message for an error without message', () => {
    store.dispatch({ type: ERROR_TYPE, error: {} });
    expect((toastify.toast as any).error.getCall(0).args[0]).toContain('Unknown error!');
  });

  it('should handle actions that carry an error without being rejected', () => {
    store.dispatch({ type: 'OTHER', error: new Error('other failure') });
    expect((toastify.toast as any).error.getCall(0).args[0]).toEqual('other failure');
  });

  describe('field error labels', () => {
    beforeEach(() => {
      registerTranslations('es', { entities: { foos: { minField: 'Campo mínimo' } }, error: { Size: 'Revise {{ fieldName }}' } });
      setCurrentLocale('es');
    });

    afterEach(() => {
      resetTranslations();
      registerTranslations('es', {});
    });

    it('field error label uses the entities prefix', () => {
      store.dispatch(VALIDATION_ERROR);
      const toastMsg = (toastify.toast as any).error.getCall(0).args[0];
      expect(toastMsg).toBe('Revise Campo mínimo');
    });
  });

  describe('alert params', () => {
    beforeEach(() => {
      registerTranslations('es', { foo: { created: 'Creado {{ param }}' } });
      setCurrentLocale('es');
    });

    afterEach(() => {
      resetTranslations();
      registerTranslations('es', {});
    });

    it.each(['12', '0'])('success toast keeps a numeric id %s', id => {
      store.dispatch({ type: SUCCESS_TYPE, payload: { status: 201, headers: { 'app-alert': 'foo.created', 'app-params': id } } });
      expect((toastify.toast as any).success.getCall(0).args[0]).toBe(`Creado ${id}`);
    });
  });

  describe('before any translation is loaded', () => {
    beforeEach(() => resetTranslations());

    afterEach(() => registerTranslations('es', {}));

    it('error toast falls back to the plain message', () => {
      store.dispatch({ type: ERROR_TYPE, error: { isAxiosError: true, message: 'Network Error' } });
      expect((toastify.toast as any).error.getCall(0).args[0]).toBe('Network Error');
    });
  });
});
