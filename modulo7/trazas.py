"""Lección 7-4: atributos de negocio en una traza de OpenTelemetry."""
from opentelemetry import trace

from modulo6.privacidad import enmascarar

tracer = trace.get_tracer("cotizaciones")


def procesar(correo_id: str, texto: str, correr_agente):
    with tracer.start_as_current_span("cotizacion") as span:
        span.set_attribute("correo.id", correo_id)
        span.set_attribute("entrada", enmascarar(texto)[:2000])  # nunca el texto original
        resultado = correr_agente(texto)
        span.set_attribute("cotizacion.folio", resultado["folio"])
        span.set_attribute("cotizacion.total_mxn", resultado["total"])
        span.set_attribute("cotizacion.requiere_revision", resultado["requiere_revision"])
        return resultado
