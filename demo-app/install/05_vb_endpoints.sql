--------------------------------------------------------------------------------
-- Endpoint allowlist rows for the demo (Parts 6-7).
-- Runs after vb_compat_pkg.sql, which creates VB_REST_ENDPOINTS.
--
-- No values to edit:
--   base_url '#SELF#'  -> vb_compat_pkg uses the host serving the APEX session
--   ORDS alias         -> read from USER_ORDS_SCHEMAS (set by 03_ords_module.sql)
--------------------------------------------------------------------------------

declare
  l_alias user_ords_schemas.pattern%type;
begin
  select pattern into l_alias from user_ords_schemas where rownum = 1;

  merge into vb_rest_endpoints t
  using (select 'demo/getEmployee' endpoint_key, 'GET' http_method, cast(null as varchar2(1000)) allowed_headers,
                'Page 50: load one employee' description from dual
         union all
         select 'demo/updateEmployee', 'PUT', 'If-Match', 'Page 50: save one employee' from dual) s
     on (t.endpoint_key = s.endpoint_key)
   when matched then update
        set t.http_method = s.http_method,
            t.url_path    = '/ords/' || l_alias || '/usx/employees/{empno}',
            t.enabled     = 'Y'
   when not matched then insert
        (endpoint_key, http_method, base_url, url_path, credential_static_id, allowed_headers, description)
        values
        (s.endpoint_key, s.http_method, '#SELF#', '/ords/' || l_alias || '/usx/employees/{empno}',
         'USX_DEMO_ORDS', s.allowed_headers, s.description);
  commit;
end;
/
