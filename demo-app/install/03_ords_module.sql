--------------------------------------------------------------------------------
-- ORDS module used by the Visual Builder-style demo (pages 50 and 51, Parts 6-7).
-- callRest -> VB_REST_PROXY -> this module, protected with OAuth2 client credentials,
-- so the demo runs without a Fusion instance.
--
-- Endpoints (relative to https://<host>/ords/<schema-alias>/):
--   GET  usx/employees/:empno   one employee as JSON
--   PUT  usx/employees/:empno   update ename, job, sal from a JSON body
--
-- ORDS 24+ also offers ORDS_SECURITY for OAuth clients, and you can do the same
-- in SQL Developer Web (REST > Security). The OAUTH calls below are the classic API.
--------------------------------------------------------------------------------

begin
  -- Skip if the schema is already REST-enabled (e.g. on apex.oracle.com).
  ords.enable_schema(p_enabled => true);

  ords.define_module(
    p_module_name    => 'usx.demo',
    p_base_path      => 'usx/',
    p_items_per_page => 25,
    p_status         => 'PUBLISHED',
    p_comments       => 'APEX Utility Showcase demo endpoints');

  ords.define_template(
    p_module_name => 'usx.demo',
    p_pattern     => 'employees/:empno');

  ords.define_handler(
    p_module_name => 'usx.demo',
    p_pattern     => 'employees/:empno',
    p_method      => 'GET',
    p_source_type => ords.source_type_collection_item,
    p_source      => q'[select empno, ename, job, sal, deptno
                          from usx_emp
                         where empno = :empno]');

  ords.define_handler(
    p_module_name => 'usx.demo',
    p_pattern     => 'employees/:empno',
    p_method      => 'PUT',
    p_source_type => ords.source_type_plsql,
    p_source      => q'[
declare
  l_body json_object_t := json_object_t.parse(:body_text);
begin
  update usx_emp
     set ename = coalesce(l_body.get_string('ename'), ename),
         job   = coalesce(l_body.get_string('job'),   job),
         sal   = coalesce(l_body.get_number('sal'),   sal)
   where empno = :empno;

  owa_util.mime_header('application/json', true);
  if sql%rowcount = 0 then
    :status_code := 404;
    htp.p('{"updated":0}');
  else
    :status_code := 200;
    htp.p('{"updated":1}');
  end if;
end;]');

  -- Protect the whole module
  ords.create_role(p_role_name => 'usx_demo_role');
  ords.define_privilege(
    p_privilege_name => 'usx.demo.priv',
    p_roles          => owa.vc_arr('usx_demo_role'),
    p_patterns       => owa.vc_arr(),
    p_modules        => owa.vc_arr('usx.demo'),
    p_label          => 'USX demo',
    p_description    => 'APEX Utility Showcase demo endpoints');

  -- OAuth2 client for server-to-server calls from APEX (client credentials flow)
  oauth.create_client(
    p_name            => 'usx_apex_client',
    p_grant_type      => 'client_credentials',
    p_owner           => 'APEX Utility Showcase',
    p_description     => 'Used by the APEX Web Credential USX_DEMO_ORDS',
    p_support_email   => 'nobody@example.com',
    p_privilege_names => 'usx.demo.priv');
  oauth.grant_client_role(
    p_client_name => 'usx_apex_client',
    p_role_name   => 'usx_demo_role');

  commit;
end;
/

-- Client id and secret for the APEX Web Credential (keep the secret out of source control):
select client_id, client_secret
  from user_ords_clients
 where name = 'usx_apex_client';
