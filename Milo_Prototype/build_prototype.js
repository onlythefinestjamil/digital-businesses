// One command for the v1 interior. generate_prototype.js writes pages 1-36
// (it loads complete_pages.js for 34-36). This script then builds the contact sheet.
require('./generate_prototype.js');
require('./make_contact_sheet.js');
