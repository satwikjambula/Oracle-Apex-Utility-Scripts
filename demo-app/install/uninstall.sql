--------------------------------------------------------------------------------
-- APEX Utility Showcase — remove every database object created by install.sql.
-- Safe to run more than once: each drop ignores "does not exist".
-- Does not delete the APEX application or the Web Credential.
--------------------------------------------------------------------------------
set define off
set serveroutput on

begin
  -- ORDS: OAuth client, privilege, role, module
  begin oauth.delete_client(p_name => 'usx_apex_client'); exception when others then null; end;
  begin ords.delete_privilege(p_name => 'usx.demo.priv'); exception when others then null; end;
  begin ords.delete_role(p_role_name => 'usx_demo_role'); exception when others then null; end;
  begin ords.delete_module(p_module_name => 'usx.demo'); exception when others then null; end;
  commit;
end;
/

drop package if exists usx_demo_pkg;
drop package if exists vb_compat_pkg;
drop table if exists usx_documents purge;
drop table if exists usx_notes purge;
drop table if exists usx_sales purge;
drop table if exists usx_emp purge;
drop table if exists usx_dept purge;
drop table if exists vb_rest_endpoints purge;
