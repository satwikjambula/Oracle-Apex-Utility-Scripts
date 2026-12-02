--------------------------------------------------------------------------------
-- USX_DEMO_PKG — AJAX callback handlers for the demo pages.
-- Each procedure writes a JSON response shaped for utils.server.process:
--   success: { "status": "S", "message": "..." }
--   failure: { "status": "E", "message": "..." }   (details go to the APEX debug log)
--------------------------------------------------------------------------------

create or replace package usx_demo_pkg authid definer as
  -- Page 10, process SAVE_NOTE:  x01 = note text
  procedure save_note;
  -- Page 10, process SAVE_DOC:   f01 = text chunks from utils.server.chunk
  procedure save_doc;
  -- Application process RAISE_SALARY (pages 30 and 40): x01 = "7839:7698", x02 = percent
  procedure raise_salary;
end usx_demo_pkg;
/

create or replace package body usx_demo_pkg as

  procedure reply(p_status in varchar2, p_message in varchar2) is
  begin
    apex_json.open_object;
    apex_json.write('status', p_status);
    apex_json.write('message', p_message);
    apex_json.close_object;
  end reply;

  procedure save_note is
  begin
    if trim(apex_application.g_x01) is null then
      reply('E', 'Type a note first');
      return;
    end if;
    insert into usx_notes (note_text) values (substr(apex_application.g_x01, 1, 4000));
    reply('S', 'Note saved');
  exception
    when others then
      apex_debug.error('usx_demo_pkg.save_note: %s', sqlerrm);
      reply('E', 'Could not save the note');
  end save_note;

  procedure save_doc is
    l_doc clob;
  begin
    dbms_lob.createtemporary(l_doc, true);
    for i in 1 .. apex_application.g_f01.count loop
      dbms_lob.append(l_doc, apex_application.g_f01(i));
    end loop;
    insert into usx_documents (doc_text) values (l_doc);
    reply('S', 'Saved ' || dbms_lob.getlength(l_doc) || ' characters in '
               || apex_application.g_f01.count || ' chunk(s)');
  exception
    when others then
      apex_debug.error('usx_demo_pkg.save_doc: %s', sqlerrm);
      reply('E', 'Could not save the document');
  end save_doc;

  procedure raise_salary is
    l_pct   number := to_number(apex_application.g_x02);
    l_count pls_integer;
  begin
    if l_pct is null or l_pct <= 0 or l_pct > 20 then
      reply('E', 'Raise must be between 0 and 20 percent');
      return;
    end if;

    update usx_emp
       set sal = round(sal * (1 + l_pct / 100), 2)
     where empno in (select to_number(column_value)
                       from apex_string.split(apex_application.g_x01, ':'));
    l_count := sql%rowcount;

    reply('S', l_count || ' salar' || case when l_count = 1 then 'y' else 'ies' end
               || ' raised by ' || l_pct || '%');
  exception
    when others then
      apex_debug.error('usx_demo_pkg.raise_salary: %s', sqlerrm);
      reply('E', 'Could not apply the raise');
  end raise_salary;

end usx_demo_pkg;
/
