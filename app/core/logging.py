import logging
import sys

def configure_logging(app):
    """Configura o sistema de logs da aplicação"""
    
    # Define o nível de log base
    log_level = logging.INFO
    
    # Configura o formato do log
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    )
    
    # Handler para saída no console (stdout)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)
    handler.setFormatter(formatter)
    
    # Adiciona o handler ao logger do Flask
    app.logger.addHandler(handler)
    app.logger.setLevel(log_level)
    
    # Configura também o logger raiz para capturar logs de outras libs
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    app.logger.info("Sistema de Logging configurado com sucesso.")