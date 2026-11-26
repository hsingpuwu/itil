# 覆盖 Django 自带的 zh-hans 本地化格式，由 settings.FORMAT_MODULE_PATH 指到这里。
# 以前靠 USE_L10N = False + settings 里的 DATE_FORMAT / DATETIME_FORMAT 实现，
# Django 5.0 移除 USE_L10N 之后只能用这种“自定义格式模块”的方式。
# 目录名必须是 zh_Hans（Linux 区分大小写），对应 LANGUAGE_CODE = 'zh-hans'。

# 模板里 {{ 日期 }} / {{ 时间 }} 的显示格式
DATE_FORMAT = 'Y-m-d'
DATETIME_FORMAT = 'Y-m-d H:i:s'

# 表单里日期的回显/解析格式：第一项用于回显，要和 date_picker.js 的 yyyy-mm-dd 一致
DATE_INPUT_FORMATS = ['%Y-%m-%d', '%Y/%m/%d']
