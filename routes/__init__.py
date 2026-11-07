"""Collects every route blueprint."""
from routes.home import bp as home_bp
from routes.register import bp as register_bp
from routes.student_login import bp as student_login_bp
from routes.scan import bp as scan_bp
from routes.mark import bp as mark_bp
from routes.change_phone import bp as change_phone_bp
from routes.teacher_login import bp as teacher_login_bp
from routes.start_class import bp as start_class_bp
from routes.roster import bp as roster_bp
from routes.sap_sheet import bp as sap_sheet_bp
from routes.admin_courses import bp as admin_courses_bp
from routes.finalize import bp as finalize_bp
from routes.course_report import bp as course_report_bp
from routes.logout import bp as logout_bp
from routes.phone_code import bp as phone_code_bp
from routes.admin_teachers import bp as admin_teachers_bp
from routes.forgot_password import bp as forgot_password_bp
from routes.live import bp as live_bp
from routes.close_class import bp as close_class_bp
from routes.export_csv import bp as export_csv_bp
from routes.sap_push import bp as sap_push_bp

ALL_BLUEPRINTS = [finalize_bp, course_report_bp, logout_bp, admin_teachers_bp, forgot_password_bp, sap_sheet_bp, roster_bp, admin_courses_bp, home_bp, register_bp, student_login_bp, scan_bp, mark_bp, change_phone_bp, teacher_login_bp, start_class_bp, phone_code_bp, live_bp, close_class_bp, export_csv_bp, sap_push_bp]