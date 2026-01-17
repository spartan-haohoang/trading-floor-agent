"""Tracing utilities for logging agent activities."""

try:
    from openai_agents import TracingProcessor, Trace, Span
except ImportError:
    # Fallback for different package names
    try:
        from agents import TracingProcessor, Trace, Span
    except ImportError:
        # Create minimal stubs if package not available
        class TracingProcessor:
            pass
        class Trace:
            pass
        class Span:
            pass
from trading_floor_agent.utils.database import write_log
import secrets
import string

ALPHANUM = string.ascii_lowercase + string.digits


def make_trace_id(tag: str) -> str:
    """
    Return a string of the form 'trace_<tag><random>',
    where the total length after 'trace_' is 32 chars.
    """
    tag += "0"
    pad_len = 32 - len(tag)
    random_suffix = "".join(secrets.choice(ALPHANUM) for _ in range(pad_len))
    return f"trace_{tag}{random_suffix}"


class LogTracer(TracingProcessor):
    """Tracer that logs agent activities to the database."""

    def get_name(self, trace_or_span: Trace | Span) -> str | None:
        """Extract name from trace ID."""
        trace_id = trace_or_span.trace_id
        name = trace_id.split("_")[1]
        if "0" in name:
            return name.split("0")[0]
        else:
            return None

    def on_trace_start(self, trace) -> None:
        """Handle trace start event."""
        name = self.get_name(trace)
        if name:
            write_log(name, "trace", f"Started: {trace.name}")

    def on_trace_end(self, trace) -> None:
        """Handle trace end event."""
        name = self.get_name(trace)
        if name:
            write_log(name, "trace", f"Ended: {trace.name}")

    def on_span_start(self, span) -> None:
        """Handle span start event."""
        name = self.get_name(span)
        type = span.span_data.type if span.span_data else "span"
        if name:
            message = "Started"
            if span.span_data:
                if span.span_data.type:
                    message += f" {span.span_data.type}"
                if hasattr(span.span_data, "name") and span.span_data.name:
                    message += f" {span.span_data.name}"
                if hasattr(span.span_data, "server") and span.span_data.server:
                    message += f" {span.span_data.server}"
            if span.error:
                message += f" {span.error}"
            write_log(name, type, message)

    def on_span_end(self, span) -> None:
        """Handle span end event."""
        name = self.get_name(span)
        type = span.span_data.type if span.span_data else "span"
        if name:
            message = "Ended"
            if span.span_data:
                if span.span_data.type:
                    message += f" {span.span_data.type}"
                if hasattr(span.span_data, "name") and span.span_data.name:
                    message += f" {span.span_data.name}"
                if hasattr(span.span_data, "server") and span.span_data.server:
                    message += f" {span.span_data.server}"
            if span.error:
                message += f" {span.error}"
            write_log(name, type, message)

    def force_flush(self) -> None:
        """Force flush logs (no-op for database)."""
        pass

    def shutdown(self) -> None:
        """Shutdown tracer (no-op)."""
        pass
