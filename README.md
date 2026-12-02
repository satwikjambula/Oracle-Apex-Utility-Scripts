# JavaScript Functions for Oracle Apex Pages
JavaScript plays an essential role in enhancing Oracle Apex applications by adding interactivity and customizing page behavior. Whether you're new to Oracle Apex or an experienced developer, incorporating common JavaScript functions can streamline your projects and improve efficiency.
This blog outlines a library of JavaScript functions that can be used within Oracle Apex applications, explains their purposes, and explores a specific example detailing how to disable the interactive grid row selector.

# What Are JavaScript Functions for Oracle Apex?
JavaScript functions take predefined actions on your Oracle Apex pages - such as modifying HTML elements, alerting errors, or performing validations. With Oracle Apex, adding custom JavaScript enhances the user experience by building dynamic features that native components can't achieve on their own.
Below, we provide a collection of useful JavaScript functions you can integrate directly, followed by step-by-step implementation details for one specific use case.

# Why JavaScript Matters in Oracle Apex
Enhanced Interactivity: Improve user experience with advanced UI behaviors.
Flexibility & Customization: Tailor pages to fit unique business requirements.
Automation of Tasks: Execute repetitive operations efficiently.
Improved Efficiency: Handle front-end validations without waiting for round trips to the server.

* Shared few of the Page level and Interactive Grid related Utlity scripts
* 1. apexUtils.js
* 2. igUtils.js

# APEX 26.x versions
Updated scripts for Oracle APEX 26.1 / 26.2 live in [`apex-26/`](apex-26/README.md): apexUtils.js 3.0, igUtils.js 3.0, and a new irUtils.js for 26.1 Interactive Report row selection.
Note: the 2.x files in this folder fail to load (a `const apex` temporal-dead-zone error); use the `apex-26/` versions.

# VBCS and JET
* [`apex-26/vbcs/`](apex-26/vbcs/README.md): Visual Builder-style action chain API for APEX (`$page` variables, `Actions.callRest`, `navigateToPage` …), with a PL/SQL proxy. Intended as the landing zone when moving VBCS apps to APEX.
* [`apex-26/jet/`](apex-26/jet/README.md): JET chart helpers for APEX chart regions.
* [`jet/`](jet/README.md): standalone AMD module for JET 19/20 and VBCS apps (Fusion / ORDS REST data providers, MutableArrayDataProvider helpers, converters, messages).

# Demo app and blog series
* [`demo-app/`](demo-app/README.md): **APEX Utility Showcase** as an importable APEXlang app ([`demo-app/apexlang/`](demo-app/apexlang/README.md)), plus SQL scripts for every DB object, page JavaScript and a page-by-page build guide, the companion app for the Medium series *Modern Oracle APEX Utilities* (one page per post).
* [`blog-assets/`](blog-assets): images used in the posts.
