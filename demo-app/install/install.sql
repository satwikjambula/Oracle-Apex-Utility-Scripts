--------------------------------------------------------------------------------
-- APEX Utility Showcase — install every database object (SQLcl / SQL*Plus)
--
--   cd demo-app/install
--   sql <user>/<password>@<db>  @install.sql
--
-- Objects created (all prefixed USX_ / VB_):
--   tables    USX_DEPT, USX_EMP, USX_SALES, USX_NOTES, USX_DOCUMENTS, VB_REST_ENDPOINTS
--   packages  USX_DEMO_PKG, VB_COMPAT_PKG
--   ORDS      module usx.demo (usx/employees/:empno GET + PUT), role usx_demo_role,
--             privilege usx.demo.priv, OAuth client usx_apex_client
--
-- The APEXlang app ships the same scripts as Supporting Objects (auto-installed on
-- import), so you only need this file to install the schema without the app.
-- Requires Oracle Database 23ai+ (BOOLEAN column, multi-row INSERT VALUES).
--------------------------------------------------------------------------------
set define off
set serveroutput on
whenever sqlerror exit failure rollback

prompt == 1/6 tables
@@01_tables.sql
prompt == 2/6 seed data
@@02_seed.sql
prompt == 3/6 ORDS module, privilege and OAuth client
@@03_ords_module.sql
prompt == 4/6 USX_DEMO_PKG
@@04_demo_pkg.sql
prompt == 5/6 VB_REST_ENDPOINTS + VB_COMPAT_PKG
@@../../apex-26/vbcs/vb_compat_pkg.sql
prompt == 6/6 endpoint rows
@@05_vb_endpoints.sql

prompt
prompt Invalid objects (expect none):
select object_type, object_name from user_objects
 where status = 'INVALID' and (object_name like 'USX%' or object_name like 'VB%');

prompt Done. Next: create Web Credential USX_DEMO_ORDS with the client id/secret shown above.
