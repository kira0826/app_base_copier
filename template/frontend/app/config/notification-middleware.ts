import { translate } from 'app/shared/i18n';
import { toast } from 'react-toastify';
import { isFulfilledAction, isRejectedAction } from 'app/shared/reducers/reducer.utils';
import { isAxiosError } from 'axios';
import { FieldErrorVM, isProblemWithMessage } from 'app/shared/http/problem-details';
import { getInterpolateFromHeaders, getMessageFromHeaders } from 'app/shared/http/headers';

type ToastMessage = {
  message?: string;
  key?: string;
  data?: any;
};

const addErrorAlert = (message: ToastMessage) => {
  console.error('Error alert:', message);
  toast.error((message.key && translate(message.key, message.data)) || message.message);
};

const getFieldErrorsToasts = (fieldErrors: FieldErrorVM[]): ToastMessage[] =>
  fieldErrors.map(fieldError => {
    if (['Min', 'Max', 'DecimalMin', 'DecimalMax'].includes(fieldError.message)) {
      fieldError.message = 'Size';
    }
    // convert 'something[14].other[4].id' to 'something[].other[].id' so translations can be written to it
    const convertedField = fieldError.field.replaceAll(/\[\d*\]/g, '[]');
    const fieldName = translate(`entities.${fieldError.objectName}.${convertedField}`);
    return { message: `Error on field "${fieldName}"`, key: `error.${fieldError.message}`, data: { fieldName } };
  });

const handleFulfilledAction = (action: any) => {
  const { payload } = action;
  if (!payload?.headers) return;

  const { alert, param } = getMessageFromHeaders(payload.headers);
  let interpolate: Record<string, string>;
  try {
    interpolate = getInterpolateFromHeaders(payload.headers);
    // A bare id (`12`, `0`) parses as a number, not as a params object: use it as {{ param }}.
    if (interpolate === null || typeof interpolate !== 'object' || Array.isArray(interpolate)) throw new TypeError('not a params object');
    for (const [key, value] of Object.entries(interpolate)) {
      interpolate[key] = translate(value);
    }
  } catch {
    interpolate = param ? { param } : {};
  }

  if (alert) {
    toast.success(translate(alert, interpolate));
  }
};

const handleResponseError = (error: any) => {
  const { response } = error;
  if (response.status === 401 || error.config?.url?.endsWith('api/account') || error.config?.url?.endsWith('api/authenticate')) {
    return;
  }

  if (response.status === 0) {
    addErrorAlert({
      message: 'Server not reachable',
      key: 'error.server.not.reachable',
    });
    return;
  }

  if (response.status === 404) {
    addErrorAlert({
      message: 'Not found',
      key: 'error.url.not.found',
    });
    return;
  }

  const { data } = response;
  const problem = isProblemWithMessage(data) ? data : null;
  if (problem?.fieldErrors) {
    getFieldErrorsToasts(problem.fieldErrors).forEach(message => addErrorAlert(message));
    return;
  }

  const { error: toastError, param } = getMessageFromHeaders(response.headers ?? {});
  /* eslint-disable-next-line no-console */
  console.log('toastError', toastError, 'param', param, 'problem', problem, 'data', data);
  if (toastError) {
    let paramData: object | string;
    try {
      paramData = param ? JSON.parse(param) : {};
    } catch {
      paramData = { entityName: translate(`global.menu.entities.${param}`) };
    }
    addErrorAlert({ key: toastError, data: paramData });
  } else if (problem?.message) {
    addErrorAlert({ message: problem.detail, key: problem.message });
  } else if (typeof data === 'string' && data !== '') {
    addErrorAlert({ message: data });
  } else {
    toast.error(data?.detail ?? data?.message ?? data?.error ?? data?.title ?? 'Unknown error!');
  }
};

const handleRejectedAction = (action: any) => {
  const { error } = action;
  if (isAxiosError(error)) {
    if (error.response) {
      handleResponseError(error);
    } else if (error.config?.url?.endsWith('api/account') && error.config?.method === 'get') {
      /* eslint-disable-next-line no-console */
      console.log('Authentication Error: Trying to access url api/account with GET.');
    } else if (error?.message === 'Network Error') {
      addErrorAlert({ key: 'error.network', message: error.message });
    } else {
      addErrorAlert({ message: error.message ?? 'Unknown error!' });
    }
  } else if (error) {
    addErrorAlert({ message: error.message ?? 'Unknown error!' });
  }
};

const notificationMiddleware = () => next => action => {
  if (isFulfilledAction(action)) {
    handleFulfilledAction(action);
  } else if (isRejectedAction(action) || action.error) {
    handleRejectedAction(action);
  }

  return next(action);
};

export default notificationMiddleware;
