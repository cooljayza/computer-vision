import logging, json

class CustomJSONFormatter(logging.Formatter):
    def __ini__(self, fmt):
        logging.Formatter._init__(self, fmt)

    def format(self, record: logging.LogRecord):
        logging.Formatter.format(self, record)
        return json.dumps(self._format_log(record), indent=2)
    
    def _format_log(self, record: logging.LogRecord):
        d = {
            'time': record.asctime,
            'process_name': record.processName,
            'process_id': record.process,
            'thread_name': record.threadName,
            'thread_id': record.thread,
            'level': record.levelname,
            'logger_name': record.name,
            'pathname': record.pathname,
            'line': record.lineno,
            'message': record.message,
            'trace': record.stack_info
        }

        if(hasattr(record,'extra_info')):
            d['req'] = record.extra_info['req']
            d['res'] = record.extra_info['res']

        return d