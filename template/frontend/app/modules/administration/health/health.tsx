import { useEffect } from 'react';
import { Badge, Button, Col, Row, Table } from 'react-bootstrap';
import { Translate } from 'app/shared/i18n';

import { faSync } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';

import { useAppDispatch, useAppSelector } from 'app/config/store';
import { getSystemHealth } from '../administration.reducer';

const HEALTHY = 'OK';

export const HealthPage = () => {
  const dispatch = useAppDispatch();

  const health = useAppSelector(state => state.administration.health);
  const isFetching = useAppSelector(state => state.administration.loading);

  useEffect(() => {
    dispatch(getSystemHealth());
  }, []);

  const fetchSystemHealth = () => {
    if (!isFetching) {
      dispatch(getSystemHealth());
    }
  };

  // django-health-check answers one entry per check: "OK" or the reason it failed.
  const checks = Object.entries(health);

  return (
    <div>
      <h2 id="health-page-heading" data-cy="healthPageHeading">
        <Translate contentKey="health.title">Health Checks</Translate>
      </h2>
      <p>
        <Button onClick={fetchSystemHealth} color={`btn ${isFetching ? 'btn-danger' : 'btn-primary'}`} disabled={isFetching}>
          <FontAwesomeIcon icon={faSync} />
          &nbsp;
          <Translate component="span" contentKey="health.refresh.button">
            Refresh
          </Translate>
        </Button>
      </p>
      <Row>
        <Col md="12">
          <Table bordered aria-describedby="health-page-heading">
            <thead>
              <tr>
                <th>
                  <Translate contentKey="health.table.service">Service Name</Translate>
                </th>
                <th>
                  <Translate contentKey="health.table.status">Status</Translate>
                </th>
                <th>
                  <Translate contentKey="health.table.details">Details</Translate>
                </th>
              </tr>
            </thead>
            <tbody>
              {checks.map(([name, result]) => (
                <tr key={name}>
                  <td>{name}</td>
                  <td>
                    <Badge bg={result === HEALTHY ? 'success' : 'danger'}>
                      <Translate contentKey={`health.status.${result === HEALTHY ? 'UP' : 'DOWN'}`} />
                    </Badge>
                  </td>
                  <td>{result === HEALTHY ? '' : result}</td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Col>
      </Row>
    </div>
  );
};

export default HealthPage;
