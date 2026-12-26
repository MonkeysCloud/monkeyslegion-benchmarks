import http from 'k6/http';
import { check } from 'k6';
import exec from 'k6/execution';
import { Counter } from 'k6/metrics';

const shared = [
  ['/bench/json', 'application/json', '{"id":17,"name":"Item 0017","active":true}'],
  ['/bench/html', 'text/html', '<!doctype html>\n<html lang="en"><title>Benchmark items</title><h1>Benchmark items</h1>\n<ul>\n<li>Item 0017</li>\n<li>Item 0018</li>\n<li>Item 0019</li>\n<li>Item 0020</li>\n</ul></html>\n'],
  ['/bench/db', 'application/json', '[{"id":17,"name":"Item 0017"},{"id":18,"name":"Item 0018"},{"id":19,"name":"Item 0019"},{"id":20,"name":"Item 0020"}]'],
];
const routes = __ENV.PROFILE === 'pages' ? [
  ['/', 'text/html', '<title>Welcome'],
  ['/about', 'text/html', '<title>About MonkeysLegion</title>'],
] : shared;
const valid = new Counter('valid_responses');
const invalid = new Counter('invalid_responses');
export const options = {
  scenarios: { http: {
    executor: 'constant-arrival-rate', rate: Number(__ENV.RATE), timeUnit: '1s',
    duration: __ENV.DURATION, preAllocatedVUs: 32, maxVUs: 128, gracefulStop: '6s',
  } },
  thresholds: { checks: ['rate==1'], http_req_failed: ['rate==0'], dropped_iterations: ['count==0'] },
  summaryTrendStats: ['avg', 'med', 'p(95)', 'p(99)', 'max'],
  systemTags: ['name', 'status', 'error', 'error_code', 'expected_response', 'scenario'],
  discardResponseBodies: false,
};
export default function () {
  const [path, type, expected] = routes[exec.scenario.iterationInTest % routes.length];
  const res = http.get(__ENV.BASE_URL + path, { redirects: 0, timeout: '5s', tags: { name: path } });
  const ok = check(res, {
    'status 200': r => r.status === 200,
    'content type': r => (r.headers['Content-Type'] || '').split(';')[0] === type,
    'fixture body': r => typeof r.body === 'string' && (__ENV.PROFILE === 'pages' ? r.body.includes(expected) : r.body === expected),
    'runtime marker': r => (r.headers['X-Bench-Worker'] || '') === (__ENV.MARKER || ''),
  }, { name: path });
  valid.add(ok ? 1 : 0, { name: path });
  invalid.add(ok ? 0 : 1, { name: path });
}
