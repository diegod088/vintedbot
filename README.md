# 🤖 Bot de Telegram para Vendedores Vinted

Bot profesional diseñado para optimizar tus publicaciones y maximizar ganancias en Vinted y plataformas de reventa.

## 🚀 Características Principales

- 📝 **Generador de Descripciones**: Crea textos profesionales con IA
- 💰 **Calculador de Precios**: Encuentra el precio perfecto para cada producto  
- #️⃣ **Generador de Hashtags**: Hashtags virales para mayor visibilidad
- 📊 **Análisis de Tendencias**: Conoce qué vende más (con IA)
- 💡 **Consejos Profesionales**: Tips inteligentes generados por IA
- 🔥 **Motivación Diaria**: Dosis de inspiración para vendedores
- 📅 **Asesorías Personalizadas**: Agenda llamadas con expertos
- 📧 **Soporte Directo**: Contacta con el equipo técnico

## 📋 Requisitos

- Python 3.7+
- Token de Bot de Telegram
- API Key de OpenAI (gratuita disponible)
- Sistema operativo: Windows, macOS, Linux

## 🛠️ Instalación

### 1. Crear el Bot con BotFather

1. Abre Telegram y busca **@BotFather**
2. Envía `/newbot`
3. Sigue las instrucciones:
   - Nombre del bot: `Vendedor Assistant Bot`
   - Username: `vendedor_assistant_bot` (o el que prefieras)
4. **¡Guarda el token!** Es una cadena como: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`

### 2. Obtener API Key de OpenAI (Gratis)

1. Ve a [platform.openai.com](https://platform.openai.com/)
2. Regístrate o inicia sesión
3. Ve a **API Keys** en el menú lateral
4. Crea una nueva API key
5. **¡Copia y guarda la key!** Es una cadena como: `sk-abc123def456...`

**Nota:** OpenAI ofrece créditos gratuitos suficientes para uso personal del bot.

### 3. Configurar el Proyecto

```bash
# Clonar o descargar los archivos
# Entrar a la carpeta del proyecto
cd "bot vinted"

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
```

### 4. Configurar Tokens y API Keys

Edita el archivo `.env` y reemplaza los valores:

```env
TELEGRAM_BOT_TOKEN=tu_token_aqui
OPENAI_API_KEY=tu_openai_api_key_aqui
```

### 5. Ejecutar el Bot

```bash
python bot.py
```

Verás el mensaje: `Bot iniciado correctamente`

## 🤖 Funcionalidades con Inteligencia Artificial

El bot integra **OpenAI GPT-3.5** para generar contenido inteligente:

- **Descripciones únicas**: Cada texto es generado específicamente para tu producto
- **Consejos personalizados**: Tips adaptados al contexto actual del mercado
- **Análisis de tendencias**: Información actualizada sobre el sector
- **Fallback automático**: Si falla la IA, usa contenido predefinido

**Coste:** La API gratuita de OpenAI incluye créditos suficientes para uso personal del bot.

## 🎯 Comandos Disponibles

| Comando | Descripción |
|---------|-------------|
| `/start` | Menú principal y bienvenida |
| `/crear_descripcion` | Genera descripciones profesionales paso a paso |
| `/sugerir_precio` | Calcula precios óptimos de venta |
| `/generador_hashtags` | Crea hashtags virales y optimizados |
| `/check_tendencias` | Muestra productos y marcas en tendencia |
| `/consejo_rapido` | Tip práctico para vender más |
| `/motivacion` | Mensaje motivacional diario |
| `/reservar_llamada` | Agenda asesoría personalizada |
| `/contactar_equipo` | Envía mensaje al soporte técnico |
| `/cancel` | Cancela cualquier flujo en curso |

## 💡 Ejemplo de Conversación

```
Usuario: /start

Bot: 🚀 BIENVENIDO A TU ASISTENTE DE VENTAS
Soy tu bot especializado en optimizar tus publicaciones...
[Menú con botones]

Usuario: [Presiona "📝 Crear Descripción"]

Bot: 📝 CREADOR DE DESCRIPCIONES PROFESIONALES
❓ ¿Qué tipo de producto vas a vender?
Ej: Vestido, Camiseta, Pantalón, Zapatos, Bolsos, etc.

Usuario: Vestido

Bot: ✅ Producto: Vestido
❓ ¿Qué marca es?
Ej: Zara, Mango, H&M, Bershka, etc.

Usuario: Zara

Bot: ✅ Marca: Zara
❓ ¿Qué talla es?
Ej: S, M, L, XL, 38, 40, 42, etc.

Usuario: M

Bot: ✅ Talla: M
[Botones de estado]
❓ ¿En qué condiciones está la prenda?

Usuario: [Presiona "✨ Como nuevo"]

Bot: ✅ Estado: Como nuevo
❓ ¿Tiene algún defecto o detalle a mencionar?

Usuario: No

Bot: 🎉 DESCRIPCIÓN GENERADA CON ÉXITO
📋 Copia y pega esto en tu publicación de Vinted:

🌟 VESTIDO ZARA 🌟

✨ Talla: M
📦 Estado: Como nuevo

🎯 Perfecto para tu día a día, ocasiones especiales o para regalar.

🔥 Impecable estado, listo para usar

💰 Precio negociable cerca del publicado.
📸 Fotos reales del producto.
🚀 Envío inmediato tras pago.

#vinted #zara #vestido #segundamano #moda #outfit #vendes
```

## 🔧 Características Técnicas

- **Framework**: python-telegram-bot v20+
- **Arquitectura**: ConversationHandler para manejo de estados
- **Validación**: Inputs numéricos con manejo de errores
- **Cancelación**: Comando `/cancel` disponible en cualquier flujo
- **Logging**: Sistema de logs para depuración
- **Modular**: Código organizado y fácil de mantener

## 📁 Estructura del Proyecto

```
bot vinted/
├── bot.py              # Código principal del bot
├── requirements.txt    # Dependencias Python
├── .env.example       # Plantilla de variables de entorno
├── .env              # Token del bot (crear desde .env.example)
└── README.md         # Este archivo
```

## 🚨 Solución de Problemas

### Bot no responde
1. Verifica que el token sea correcto
2. Asegúrate de que el bot esté en ejecución
3. Revisa la consola para mensajes de error

### Error de importación
```bash
# Reinstalar dependencias
pip install -r requirements.txt --upgrade
```

### Token inválido
1. Ve a @BotFather en Telegram
2. Usa `/revoke` para generar un nuevo token
3. Actualiza el archivo `.env`

## 🔄 Actualizaciones Futuras

- [ ] Integración con API real de Vinted
- [ ] Sistema de analytics de ventas
- [ ] Alertas de precios competitivos
- [ ] Plantillas personalizables
- [ ] Integración con otras plataformas

## 📞 Soporte

Si necesitas ayuda:
1. Usa `/contactar_equipo` en el bot
2. Revisa este README
3. Consulta la documentación oficial de python-telegram-bot

## 📄 Licencia

Este proyecto es de código abierto y disponible para uso comercial y personal.

---

**¡Ahora estás listo para vender más y mejor con tu asistente virtual! 🎯💰**
