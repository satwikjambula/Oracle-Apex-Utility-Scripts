--------------------------------------------------------------------------------
-- Seed data for the APEX Utility Showcase
-- Uses the multi-row INSERT ... VALUES syntax of Database 23ai. On 19c, split the
-- USX_EMP insert into one INSERT per row.
--------------------------------------------------------------------------------

insert into usx_dept values (10, 'ACCOUNTING', 'NEW YORK');
insert into usx_dept values (20, 'RESEARCH',   'DALLAS');
insert into usx_dept values (30, 'SALES',      'CHICAGO');
insert into usx_dept values (40, 'OPERATIONS', 'BOSTON');

insert into usx_emp (empno, ename, job, mgr, hiredate, sal, comm, deptno, is_active, is_manager, bio) values
  (7839, 'KING',   'PRESIDENT', null, date '2011-11-17', 5000, null, 10, true,  'Y', 'Runs the company. Prefers one-page summaries.'),
  (7698, 'BLAKE',  'MANAGER',   7839, date '2011-05-01', 2850, null, 30, true,  'Y', 'Sales manager, Chicago office.'),
  (7782, 'CLARK',  'MANAGER',   7839, date '2011-06-09', 2450, null, 10, true,  'Y', 'Accounting manager. Owns month-end close.'),
  (7566, 'JONES',  'MANAGER',   7839, date '2011-04-02', 2975, null, 20, true,  'Y', 'Research manager, Dallas.'),
  (7788, 'SCOTT',  'ANALYST',   7566, date '2017-04-19', 3000, null, 20, true,  'N', 'Analyst. Writes most of the PL/SQL.'),
  (7902, 'FORD',   'ANALYST',   7566, date '2011-12-03', 3000, null, 20, true,  'N', 'Analyst. Reviews every data model.'),
  (7369, 'SMITH',  'CLERK',     7902, date '2010-12-17',  800, null, 20, true,  'N', 'Clerk, research department.'),
  (7499, 'ALLEN',  'SALESMAN',  7698, date '2011-02-20', 1600,  300, 30, true,  'N', 'Top salesman two years running.'),
  (7521, 'WARD',   'SALESMAN',  7698, date '2011-02-22', 1250,  500, 30, true,  'N', 'Covers the north-east accounts.'),
  (7654, 'MARTIN', 'SALESMAN',  7698, date '2011-09-28', 1250, 1400, 30, false, 'N', 'On leave. Accounts reassigned to WARD.'),
  (7844, 'TURNER', 'SALESMAN',  7698, date '2011-09-08', 1500,    0, 30, true,  'N', 'New-business specialist.'),
  (7876, 'ADAMS',  'CLERK',     7788, date '2017-05-23', 1100, null, 20, true,  'N', 'Clerk. Joined with SCOTT''s team.'),
  (7900, 'JAMES',  'CLERK',     7698, date '2011-12-03',  950, null, 30, true,  'N', 'Clerk, sales operations.'),
  (7934, 'MILLER', 'CLERK',     7782, date '2012-01-23', 1300, null, 10, true,  'N', 'Clerk, accounting. Handles accruals.');

-- 12 months x 3 regions of revenue for the charts
insert into usx_sales (region, month_dt, revenue)
select r.region,
       add_months(date '2026-01-01', m.n - 1),
       round(r.base * (1 + 0.04 * (m.n - 1)) * (1 + 0.08 * sin(m.n)), 2)
  from (select 'Americas' region, 820000 base from dual union all
        select 'EMEA',            610000      from dual union all
        select 'APAC',            430000      from dual) r
 cross join (select level n from dual connect by level <= 12) m;

commit;
