--------------------------------------------------------------------------------
-- Endpoint allowlist rows for the demo (Parts 6-7).
-- Run AFTER ../../apex-26/vbcs/vb_compat_pkg.sql, which creates VB_REST_ENDPOINTS.
--
-- Replace the two substitution values:
--   &HOST.         e.g. https://apex.oracle.com           (no trailing slash)
--   &ORDS_ALIAS.   your schema's ORDS alias, e.g. myschema
-- In SQL Workshop, edit the literals below instead (it doesn't prompt for &vars).
--------------------------------------------------------------------------------

insert into vb_rest_endpoints
  (endpoint_key, http_method, base_url, url_path, credential_static_id, description)
values
  ('demo/getEmployee', 'GET', '&HOST.', '/ords/&ORDS_ALIAS./usx/employees/{empno}',
   'USX_DEMO_ORDS', 'Page 50: load one employee');

insert into vb_rest_endpoints
  (endpoint_key, http_method, base_url, url_path, credential_static_id, allowed_headers, description)
values
  ('demo/updateEmployee', 'PUT', '&HOST.', '/ords/&ORDS_ALIAS./usx/employees/{empno}',
   'USX_DEMO_ORDS', 'If-Match', 'Page 50: save one employee');

commit;
