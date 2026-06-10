-- 1. Creación de la Base de Datos para la Feria de Proyectos
CREATE DATABASE SistemaMonitoreoPreventivo;
GO

USE SistemaMonitoreoPreventivo;
GO

-- 2. Creación de la Tabla de Historial de Variables Críticas (In-Process)
CREATE TABLE HistorialMonitoreo (
    id_registro INT IDENTITY(1,1) NOT NULL,
    fecha_hora DATETIME DEFAULT GETDATE() NOT NULL,
    id_maquina VARCHAR(20) NOT NULL,
    temperatura DECIMAL(5,2) NOT NULL,
    presion DECIMAL(4,2) NOT NULL,
    
    CONSTRAINT PK_HistorialMonitoreo PRIMARY KEY (id_registro)
);
GO

-- 3. Creación de la Tabla de Registro Histórico de Alertas (Auditoría de Calidad/Mano de Obra)
CREATE TABLE RegistroAlertas (
    id_alerta INT IDENTITY(1,1) NOT NULL,
    fecha_hora_alerta DATETIME DEFAULT GETDATE() NOT NULL,
    id_maquina VARCHAR(20) NOT NULL,
    estado_disparado VARCHAR(15) NOT NULL,
    variable_desviada VARCHAR(20) NOT NULL,
    valor_lectura DECIMAL(5,2) NOT NULL,
    descripcion_poe VARCHAR(255) NOT NULL,
    
    CONSTRAINT PK_RegistroAlertas PRIMARY KEY (id_alerta),
    -- Restricción para garantizar el estándar riguroso de alertas del sistema preventivo
    CONSTRAINT CHK_EstadoDisparado CHECK (estado_disparado IN ('PREVENTIVO', 'CRITICO')),
    CONSTRAINT CHK_VariableDesviada CHECK (variable_desviada IN ('TEMPERATURA', 'PRESION'))
);
GO

-- 4. Creación de Índices para optimizar las consultas en tiempo real desde el Dashboard
CREATE NONCLUSTERED INDEX IX_Historial_FechaMaq 
ON HistorialMonitoreo (fecha_hora DESC, id_maquina);
GO