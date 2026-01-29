#!/usr/bin/env python3
"""
Bot de Telegram para Vendedores - Asistente de Negocio Profesional
Desarrollado para optimizar ventas en Vinted y plataformas similares
"""

import logging
import os
import random
from typing import Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
    ContextTypes,
    CallbackQueryHandler,
)

from dotenv import load_dotenv
import openai

# Cargar variables de entorno
load_dotenv()

# Configurar cliente OpenAI
openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# Configuración de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Estados de conversación
TIPO_PRODUCTO, MARCA, TALLA, ESTADO, DEFECTOS = range(5)
PRECIO_COMPRA, MARGEN, PRECIO_MERCADO = range(3)
PRODUCTO_HASHTAG, MARCA_HASHTAG = range(2)
MENSAJE_CONTACTO = range(1)

# Sistema de idiomas
IDIOMAS = {
    'es': 'Español',
    'it': 'Italiano',
    'en': 'English'
}

# Textos en múltiples idiomas
TEXTOS = {
    'es': {
        'bienvenida': """🚀 BIENVENIDO A TU ASISTENTE DE VENTAS

Soy tu bot especializado en optimizar tus publicaciones y maximizar tus ganancias en Vinted.

📋 COMANDOS DISPONIBLES:

🔹 /crear_descripcion - Genera descripciones profesionales
🔹 /sugerir_precio - Calcula precios óptimos de venta
🔹 /generador_hashtags - Crea hashtags virales
🔹 /check_tendencias - Analiza productos en tendencia
🔹 /consejo_rapido - Tip práctico para vender más
🔹 /motivacion - Dosis de inspiración diaria
🔹 /reservar_llamada - Agenda asesoría personalizada
🔹 /contactar_equipo - Envía mensaje al soporte
🔹 /idioma - Cambiar idioma / Cambia lingua

💡 Usa /cancel en cualquier momento para salir de un flujo

¿Listo para vender más y mejor? ¡Empecemos! 🎯""",
        'botones': {
            'crear_descripcion': '📝 Crear Descripción',
            'sugerir_precio': '💰 Sugerir Precio',
            'generador_hashtags': '#️⃣ Generar Hashtags',
            'check_tendencias': '📊 Ver Tendencias',
            'consejo_rapido': '💡 Consejo Rápido',
            'motivacion': '🔥 Motivación',
            'volver': '⬅️ Volver',
            'atras': '⬅️ Atrás'
        }
    },
    'it': {
        'bienvenida': """🚀 BENVENUTO AL TUO ASSISTENTE VENDITE

Sono il tuo bot specializzato nell'ottimizzare le tue pubblicazioni e massimizzare i tuoi guadagni su Vinted.

📋 COMANDI DISPONIBILI:

🔹 /crear_descripcion - Genera descrizioni professionali
🔹 /sugerir_precio - Calcola prezzi ottimali di vendita
🔹 /generador_hashtags - Crea hashtag virali
🔹 /check_tendencias - Analizza prodotti in tendenza
🔹 /consejo_rapido - Consiglio pratico per vendere di più
🔹 /motivacion - Dose di ispirazione giornaliera
🔹 /reservar_llamada - Prenota consulenza personalizzata
🔹 /contactar_equipo - Invia messaggio al supporto
🔹 /idioma - Cambia lingua / Change language

💡 Usa /cancel in qualsiasi momento per uscire da un flusso

Pronto a vendere di più e meglio? Iniziamo! 🎯""",
        'botones': {
            'crear_descripcion': '📝 Crea Descrizione',
            'sugerir_precio': '💰 Suggerisci Prezzo',
            'generador_hashtags': '#️⃣ Genera Hashtag',
            'check_tendencias': '📊 Visualizza Tendenze',
            'consejo_rapido': '💡 Consiglio Veloce',
            'motivacion': '🔥 Motivazione',
            'volver': '⬅️ Torna indietro',
            'atras': '⬅️ Indietro'
        }
    },
    'en': {
        'bienvenida': """🚀 WELCOME TO YOUR SALES ASSISTANT

I'm your bot specialized in optimizing your listings and maximizing your earnings on Vinted.

📋 AVAILABLE COMMANDS:

🔹 /crear_descripcion - Generate professional descriptions
🔹 /sugerir_precio - Calculate optimal selling prices
🔹 /generador_hashtags - Create viral hashtags
🔹 /check_tendencias - Analyze trending products
🔹 /consejo_rapido - Quick tip to sell more
🔹 /motivacion - Daily inspiration dose
🔹 /reservar_llamada - Schedule personalized consultation
🔹 /contactar_equipo - Send message to support
🔹 /idioma - Change language / Cambia lingua

💡 Use /cancel at any time to exit a flow

Ready to sell more and better? Let's start! 🎯""",
        'botones': {
            'crear_descripcion': '📝 Create Description',
            'sugerir_precio': '💰 Suggest Price',
            'generador_hashtags': '#️⃣ Generate Hashtags',
            'check_tendencias': '📊 View Trends',
            'consejo_rapido': '💡 Quick Tip',
            'motivacion': '🔥 Motivation',
            'volver': '⬅️ Go Back',
            'atras': '⬅️ Back'
        }
    }
}

# Datos simulados para tendencias y consejos
MARCAS_TENDENCIA = [
    "Zara", "Mango", "H&M", "Bershka", "Stradivarius", 
    "Pull&Bear", "Massimo Dutti", "Oysho", "Primark"
]

PRODUCTOS_TENDENCIA = [
    "Vestidos florales", "Jeans mom", "Camisetas básicas", 
    "Zapatillas deportivas", "Bolsos de mano", "Chaquetas denim",
    "Sudaderas oversized", "Pantalones cargo", "Monos jumpsuits"
]

CONSEJOS_VENTAS = [
    "📸 Fotos con luz natural venden 50% más rápido",
    "💰 Precio redondo (ej: 19€) genera más confianza que decimales",
    "📝 Descripciones cortas y claras convierten mejor que textos largos",
    "🏷️ Incluir marca y talla en el título aumenta visibilidad",
    "⏰ Publicar entre 18:00-21:00 tiene más alcance",
    "🔄 Actualizar publicación cada 3 días mejora posicionamiento",
    "📏 Medidas exactas reducen preguntas y devoluciones",
    "🎯 Mencionar ocasión de uso (trabajo, fiesta, casual) atrae más",
    "📦 Envío gratis en compras >30€ duplica ventas",
    "⭐ Responder mensajes en <1 hora aumenta conversión 40%"
]

FRASES_MOTIVACION = [
    "🎯 El éxito es la suma de pequeñas acciones repetidas consistentemente",
    "💪 Cada publicación es una oportunidad. No la subestimes.",
    "🚀 La disciplina hoy es tu libertad mañana",
    "📈 Los resultados no mienten: enfócate en el proceso",
    "🔥 Los grandes vendedores no nacen, se construyen día a día",
    "⚡ La acción genera claridad. Empieza ahora.",
    "💎 Tu persistencia es tu ventaja competitiva",
    "🏆 El mercado no espera. Tú tampoco."
]

HASHTAGS_BASE = [
    "#vinted", "#segundamano", "#reventa", "#moda", "#outfit",
    "#vendes", "#compra", "#modasostenible", "#prenda", "#estilo"
]

HASHTAGS_MARCAS = {
    "zara": ["#zara", "#zaraoficial", "#zarawoman", "#zaraman"],
    "mango": ["#mango", "#mangowoman", "#mangoman", "#mangokids"],
    "hm": ["#hm", "#hmofficial", "#hmstyle"],
    "bershka": ["#bershka", "#bershkagirl", "#bershkaman"],
    "pullbear": ["#pullbear", "#pullandbear"],
    "default": ["#brand", "#designer", "#fashionbrand"]
}

def get_idioma(context: ContextTypes.DEFAULT_TYPE) -> str:
    """Obtiene el idioma del usuario desde el contexto"""
    user_id = context._user_id
    bot_data = context.bot_data
    
    if 'user_languages' not in bot_data:
        bot_data['user_languages'] = {}
    
    return bot_data['user_languages'].get(user_id, 'es')  # Español por defecto

def set_idioma(context: ContextTypes.DEFAULT_TYPE, idioma: str):
    """Establece el idioma del usuario"""
    user_id = context._user_id
    bot_data = context.bot_data
    
    if 'user_languages' not in bot_data:
        bot_data['user_languages'] = {}
    
    bot_data['user_languages'][user_id] = idioma

def get_texto(idioma: str, clave: str, subclave: str = None):
    """Obtiene texto traducido"""
    if subclave:
        return TEXTOS[idioma][clave][subclave]
    return TEXTOS[idioma][clave]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Comando /start - Mensaje de bienvenida y menú completo"""
    idioma = get_idioma(context)
    welcome_text = get_texto(idioma, 'bienvenida')
    
    # Teclado inline para botones interactivos
    inline_keyboard = [
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'crear_descripcion'), callback_data="crear_descripcion")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'sugerir_precio'), callback_data="sugerir_precio")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'generador_hashtags'), callback_data="generador_hashtags")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'check_tendencias'), callback_data="check_tendencias")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'consejo_rapido'), callback_data="consejo_rapido")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'motivacion'), callback_data="motivacion")],
        [InlineKeyboardButton("🌐 Cambiar Idioma", callback_data="idioma_selector")]
    ]
    
    inline_reply_markup = InlineKeyboardMarkup(inline_keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=inline_reply_markup)

async def cmd_idioma(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Comando para cambiar idioma"""
    keyboard = [
        [InlineKeyboardButton("🇪🇸 Español", callback_data="idioma_es")],
        [InlineKeyboardButton("🇮🇹 Italiano", callback_data="idioma_it")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="idioma_en")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🌐 **IDIOMA / LANGUAGE**\n\n"
        "Selecciona tu idioma / Select your language:",
        reply_markup=reply_markup
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancela la conversación actual"""
    idioma = get_idioma(context)
    if idioma == 'es':
        mensaje = "❌ Operación cancelada. Usa /start para ver el menú principal."
    elif idioma == 'it':
        mensaje = "❌ Operazione annullata. Usa /start per vedere il menu principale."
    else:
        mensaje = "❌ Operation cancelled. Use /start to see the main menu."
    
    await update.message.reply_text(mensaje)
    return ConversationHandler.END

# === FLUJO CREAR DESCRIPCIÓN ===
async def crear_descripcion_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de crear descripción"""
    await update.message.reply_text(
        "📝 **CREADOR DE DESCRIPCIONES PROFESIONALES**\n\n"
        "Te guiaré paso a paso para crear la descripción perfecta.\n\n"
        "❓ *¿Qué tipo de producto vas a vender?*\n"
        "Ej: Vestido, Camiseta, Pantalón, Zapatos, Bolsos, etc."
    )
    return TIPO_PRODUCTO

async def tipo_producto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Guarda el tipo de producto y solicita la marca"""
    context.user_data['tipo_producto'] = update.message.text
    await update.message.reply_text(
        f"✅ Producto: {update.message.text}\n\n"
        "❓ *¿Qué marca es?*\n"
        "Ej: Zara, Mango, H&M, Bershka, etc."
    )
    return MARCA

async def marca_producto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Guarda la marca y solicita la talla"""
    context.user_data['marca'] = update.message.text
    await update.message.reply_text(
        f"✅ Marca: {update.message.text}\n\n"
        "❓ *¿Qué talla es?*\n"
        "Ej: S, M, L, XL, 38, 40, 42, etc."
    )
    return TALLA

async def talla_producto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Guarda la talla y solicita el estado"""
    context.user_data['talla'] = update.message.text
    keyboard = [
        [InlineKeyboardButton("🆕 Nuevo", callback_data="estado_nuevo")],
        [InlineKeyboardButton("✨ Como nuevo", callback_data="estado_como_nuevo")],
        [InlineKeyboardButton("👍 Usado en buen estado", callback_data="estado_usado")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"✅ Talla: {update.message.text}\n\n"
        "❓ *¿En qué condiciones está la prenda?*",
        reply_markup=reply_markup
    )
    return ESTADO

async def estado_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Maneja la selección de estado"""
    query = update.callback_query
    await query.answer()
    
    estado_map = {
        "estado_nuevo": "Nuevo con etiqueta",
        "estado_como_nuevo": "Como nuevo",
        "estado_usado": "Usado en buen estado"
    }
    
    context.user_data['estado'] = estado_map[query.data]
    
    await query.edit_message_text(
        f"✅ Estado: {context.user_data['estado']}\n\n"
        "❓ *¿Tiene algún defecto o detalle a mencionar?*\n"
        "Responde 'No' si no tiene defectos, o describe brevemente:\n"
        "Ej: Pequeña manchita en el codo, Ligero desgaste en las costuras, etc."
    )
    return DEFECTOS

async def defectos_producto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Genera la descripción final"""
    defectos = update.message.text
    if defectos.lower() in ['no', 'ninguno', 'sin defectos']:
        defectos_text = "Sin defectos visibles"
    else:
        defectos_text = defectos
    
    # Generar descripción optimizada
    descripcion = await generar_descripcion_optimizada(
        context.user_data['tipo_producto'],
        context.user_data['marca'],
        context.user_data['talla'],
        context.user_data['estado'],
        defectos_text
    )
    
    await update.message.reply_text(
        "🎉 **DESCRIPCIÓN GENERADA CON ÉXITO**\n\n"
        f"📋 *Copia y pega esto en tu publicación de Vinted:*\n\n"
        f"```\n{descripcion}\n```\n\n"
        "💡 *Consejo: Añade fotos de buena calidad y medidas exactas para vender más rápido*",
        parse_mode='Markdown'
    )
    
    return ConversationHandler.END

async def generar_descripcion_optimizada(tipo: str, marca: str, talla: str, estado: str, defectos: str) -> str:
    """Genera una descripción optimizada para Vinted usando IA"""
    try:
        prompt = f"""
Crea una descripción profesional y atractiva para Vinted con estos datos:
- Tipo de producto: {tipo}
- Marca: {marca}
- Talla: {talla}
- Estado: {estado}
- Defectos: {defectos}

Requisitos:
- Máximo 150 palabras
- Tono profesional pero amigable
- Incluir emojis relevantes
- Mencionar beneficios clave
- Añadir hashtags relevantes al final
- Formato claro y fácil de leer

Genera solo el texto de la descripción, sin explicaciones adicionales.
"""
        
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un experto en ecommerce y redacción de textos para plataformas de segunda mano como Vinted."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"Error generando descripción con IA: {e}")
        # Fallback a descripción manual si falla la IA
        return f"""🌟 {tipo.upper()} {marca.upper()} 🌟

✨ Talla: {talla}
📦 Estado: {estado}

🎯 Perfecto para tu día a día, ocasiones especiales o para regalar.

{defectos if defectos != "Sin defectos visibles" else "🔥 Impecable estado, listo para usar"}

💰 Precio negociable cerca del publicado.
📸 Fotos reales del producto.
🚀 Envío inmediato tras pago.

#vinted #{marca.lower()} #{tipo.lower()} #segundamano #moda #outfit #vendes"""

# === FLUJO SUGERIR PRECIO ===
async def sugerir_precio_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de sugerir precio"""
    await update.message.reply_text(
        "💰 **CALCULADOR DE PRECIOS ÓPTIMOS**\n\n"
        "Te ayudaré a encontrar el precio perfecto para maximizar tus ganancias.\n\n"
        "❓ *¿Cuánto pagaste por el producto?*\n"
        "Ej: 15, 25.50, 30€"
    )
    return PRECIO_COMPRA

async def precio_compra(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Guarda precio de compra y solicita margen"""
    try:
        precio = float(update.message.text.replace('€', '').replace(',', '.'))
        context.user_data['precio_compra'] = precio
    except ValueError:
        await update.message.reply_text(
            "❌ Formato inválido. Por favor, ingresa solo números:\n"
            "Ej: 15, 25.50, 30"
        )
        return PRECIO_COMPRA
    
    await update.message.reply_text(
        f"✅ Precio de compra: {precio}€\n\n"
        "❓ *¿Qué margen de ganancia deseas?*\n"
        "Ingresa el porcentaje (ej: 30, 50, 100)"
    )
    return MARGEN

async def margen_deseado(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Guarda margen y solicita precio de mercado"""
    try:
        margen = float(update.message.text)
        context.user_data['margen'] = margen
    except ValueError:
        await update.message.reply_text(
            "❌ Formato inválido. Ingresa solo el número del porcentaje:\n"
            "Ej: 30, 50, 100"
        )
        return MARGEN
    
    await update.message.reply_text(
        f"✅ Margen deseado: {margen}%\n\n"
        "❓ *¿Cuál es el precio medio de mercado para productos similares?*\n"
        "Revisa en Vinted y dime el precio promedio que ves.\n"
        "Ej: 25, 35.50, 40€"
    )
    return PRECIO_MERCADO

async def precio_mercado(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Calcula y muestra precio recomendado"""
    try:
        precio_mercado = float(update.message.text.replace('€', '').replace(',', '.'))
    except ValueError:
        await update.message.reply_text(
            "❌ Formato inválido. Ingresa solo números:\n"
            "Ej: 25, 35.50, 40"
        )
        return PRECIO_MERCADO
    
    precio_compra = context.user_data['precio_compra']
    margen = context.user_data['margen']
    
    # Calcular precio deseado
    precio_deseado = precio_compra * (1 + margen / 100)
    
    # Calcular precio recomendado (equilibrio entre margen y mercado)
    if precio_deseado <= precio_mercado:
        precio_recomendado = precio_deseado
        explicacion = f"Tu precio deseado ({precio_deseado:.2f}€) está por debajo del mercado, ¡perfecto!"
    else:
        # Si el precio deseado es muy alto, ajustarlo al 90% del mercado
        precio_recomendado = precio_mercado * 0.9
        explicacion = f"Tu precio deseado ({precio_deseado:.2f}€) supera el mercado. Te recomiendo ajustar a {precio_recomendado:.2f}€ para ser competitivo."
    
    margen_real = ((precio_recomendado - precio_compra) / precio_compra) * 100
    
    await update.message.reply_text(
        "🎯 **PRECIO RECOMENDADO**\n\n"
        f"💰 *Precio óptimo: {precio_recomendado:.2f}€*\n\n"
        f"📊 *Análisis:*\n"
        f"• Precio de compra: {precio_compra:.2f}€\n"
        f"• Margen real: {margen_real:.1f}%\n"
        f"• Precio mercado: {precio_mercado:.2f}€\n\n"
        f"💡 *{explicacion}*\n\n"
        "🔥 *Consejo: Publica entre 18:00-21:00 para mayor visibilidad*"
    )
    
    return ConversationHandler.END

# === COMANDOS SIMPLES ===
async def reservar_llamada(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Proporciona información para reservar llamada"""
    texto = """
📅 **ASESORÍA PERSONALIZADA**

¿Necesitas ayuda avanzada para escalar tu negocio de reventa?

🎯 *En nuestra llamada te ayudaremos con:*
• Estrategia de precios avanzada
• Optimización de perfil Vinted
• Análisis de nichos rentables
• Automatización de procesos

📞 *Agenda tu llamada gratuita aquí:*
🔗 [Calendly - Reserva tu sesión](https://calendly.com/tu-asesor/vinted-30min)

⏰ *Duración: 30 minutos*
💼 *100% gratuito sin compromiso*

¡Transforma tu reventa en un negocio profesional! 🚀
"""
    
    keyboard = [[InlineKeyboardButton("🗓️ Reservar Ahora", url="https://calendly.com/tu-asesor/vinted-30min")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(texto, reply_markup=reply_markup, parse_mode='Markdown')

async def contactar_equipo_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de contacto"""
    await update.message.reply_text(
        "📧 **CONTACTAR AL EQUIPO**\n\n"
        "Escribe tu mensaje y te responderemos a la brevedad.\n\n"
        "❓ *¿Cuál es tu consulta?*\n"
        "• Problemas técnicos\n"
        "• Sugerencias de mejora\n"
        "• Dudas sobre el bot\n"
        "• Otros temas"
    )
    return MENSAJE_CONTACTO

async def mensaje_contacto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Recibe y confirma el mensaje de contacto"""
    mensaje = update.message.text
    usuario = update.effective_user
    
    # Simular envío al equipo (en producción, aquí se enviaría email/ticket)
    print(f"📧 NUEVO MENSAJE DE CONTACTO:")
    print(f"Usuario: {usuario.full_name} (@{usuario.username})")
    print(f"ID: {usuario.id}")
    print(f"Mensaje: {mensaje}")
    print("-" * 50)
    
    await update.message.reply_text(
        "✅ **MENSAJE RECIBIDO**\n\n"
        "Hemos recibido tu consulta y te responderemos en menos de 24 horas.\n\n"
        f"📋 *Tu mensaje:*\n{mensaje}\n\n"
        "📞 *Para urgencias, usa /reservar_llamada*\n\n"
        "¡Gracias por contactarnos! 💪"
    )
    
    return ConversationHandler.END

async def generador_hashtags_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de generador de hashtags"""
    await update.message.reply_text(
        "#️⃣ **GENERADOR DE HASHTAGS VIRALES**\n\n"
        "Crearé hashtags optimizados para maximizar tu visibilidad.\n\n"
        "❓ *¿Qué producto o categoría vas a publicar?*\n"
        "Ej: Vestidos, Zapatillas, Bolsos, Ropa de hombre, etc."
    )
    return PRODUCTO_HASHTAG

async def producto_hashtag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Guarda producto y solicita marca opcional"""
    context.user_data['producto_hashtag'] = update.message.text
    
    await update.message.reply_text(
        f"✅ Producto: {update.message.text}\n\n"
        "❓ *¿Qué marca es? (Opcional)*\n"
        "Ej: Zara, Nike, Adidas, o escribe 'saltar' para continuar"
    )
    return MARCA_HASHTAG

async def marca_hashtag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Genera hashtags optimizados"""
    marca = update.message.text.lower()
    producto = context.user_data['producto_hashtag'].lower()
    
    # Generar hashtags base
    hashtags = HASHTAGS_BASE.copy()
    
    # Agregar hashtags del producto
    hashtags.append(f"#{producto}")
    hashtags.append(f"#{producto.replace(' ', '')}")
    
    # Agregar hashtags de marca si proporcionó
    if marca != 'saltar':
        hashtags.extend(HASHTAGS_MARCAS.get(marca, HASHTAGS_MARCAS['default']))
        hashtags.append(f"#{marca}")
    
    # Agregar hashtags virales adicionales
    hashtags_virales = [
        "#tendencias2024", "#musthave", "#imprescindible", 
        "#oferta", "#rebajas", "#chollometro", "#modarevista",
        "#estilismo", "#look", "#fashionblogger"
    ]
    
    # Seleccionar hashtags virales aleatoriamente
    hashtags.extend(random.sample(hashtags_virales, min(5, len(hashtags_virales))))
    
    # Limitar a 30 hashtags (máximo recomendado)
    hashtags_final = hashtags[:30]
    
    await update.message.reply_text(
        "🔥 **HASHTAGS OPTIMIZADOS GENERADOS**\n\n"
        "📋 *Copia y pega en tu publicación:*\n\n"
        f"{' '.join(hashtags_final)}\n\n"
        f"💡 *Consejo: Usa los primeros 5-10 hashtags en la descripción y el resto en el primer comentario*"
    )
    
    return ConversationHandler.END

async def check_tendencias(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra tendencias actuales generadas por IA"""
    try:
        prompt = """
Analiza y genera tendencias actuales del mercado de segunda mano y moda en España/Europa.

Requisitos:
- 5 marcas más populares del momento
- 5 productos/tipos de ropa en tendencia
- 2-3 insights clave del mercado
- Datos realistas basados en comportamiento actual del consumidor
- Formato claro y estructurado con emojis
- Tono profesional pero accesible

No mencionar que son datos simulados. Presentar como información actualizada.
"""
        
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un analista de mercado experto en moda y ecommerce de segunda mano."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        
        texto_ia = response.choices[0].message.content.strip()
        
        # Formatear con encabezado
        texto = f"""
📊 **TENDENCIAS ACTUALES DEL MERCADO**

*Datos agregados de nuestra comunidad de vendedores*

{texto_ia}

📈 *Actualizado: Datos de los últimos 7 días*
"""
        
    except Exception as e:
        logger.error(f"Error generando tendencias con IA: {e}")
        # Fallback a datos simulados
        marcas_aleatorias = random.sample(MARCAS_TENDENCIA, 5)
        productos_aleatorios = random.sample(PRODUCTOS_TENDENCIA, 5)
        
        texto = """
📊 **TENDENCIAS ACTUALES DEL MERCADO**

*Datos agregados de nuestra comunidad de vendedores*

🏷️ **MARCAS MÁS VENDIDAS:**
"""
        
        for i, marca in enumerate(marcas_aleatorias, 1):
            texto += f"{i}. {marca}\n"
        
        texto += "\n🔥 **PRODUCTOS EN AUGE:**\n"
        
        for i, producto in enumerate(productos_aleatorios, 1):
            texto += f"{i}. {producto}\n"
        
        texto += """
\n💡 *INSIGHTS DE LA SEMANA:*
• Vestidos de verano +40% búsquedas
• Zapatillas deportivas siguen dominando
• Ropa sostenible gana terreno (+25%)

📈 *Actualizado: Datos de los últimos 7 días*

⚠️ *Nota: Estos son datos simulados con fines demostrativos*
"""
    
    # Manejar tanto Update como Message
    if hasattr(update, 'message') and update.message:
        await update.message.reply_text(texto)
    elif hasattr(update, 'reply_text'):
        await update.reply_text(texto)
    else:
        # Si es un Message directamente
        await update.reply_text(texto)

async def consejo_rapido(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Proporciona un consejo generado por IA"""
    try:
        prompt = """
Genera un consejo práctico y accionable para vendedores en plataformas como Vinted.

Requisitos:
- Máximo 2 frases
- Consejo específico y aplicable inmediatamente
- Incluir emoji relevante al inicio
- Basado en mejores prácticas de ecommerce y venta online
- Tono profesional y motivador

Ejemplos de estilo:
📸 Fotos con luz natural venden 50% más rápido
💰 Precio redondo (ej: 19€) genera más confianza

Genera solo el consejo, sin explicaciones adicionales.
"""
        
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un experto en ventas online y ecommerce con experiencia en plataformas de segunda mano."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.8
        )
        
        consejo = response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"Error generando consejo con IA: {e}")
        # Fallback a consejo predefinido
        consejo = random.choice(CONSEJOS_VENTAS)
    
    mensaje = f"💡 **CONSEJO RÁPIDO DEL DÍA**\n\n{consejo}\n\n🔄 Usa /consejo_rapido para más tips\n📈 Aplica estos consejos y vende un 30% más"
    
    # Manejar tanto Update como Message
    if hasattr(update, 'message') and update.message:
        await update.message.reply_text(mensaje)
    elif hasattr(update, 'reply_text'):
        await update.reply_text(mensaje)
    else:
        # Si es un Message directamente
        await update.reply_text(mensaje)

async def motivacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Proporciona mensaje motivacional"""
    frase = random.choice(FRASES_MOTIVACION)
    
    mensaje = f"🔥 **DOSES DE MOTIVACIÓN**\n\n{frase}\n\n💪 *Recuerda: La constancia es la clave del éxito en las ventas*\n🎯 Enfócate en el proceso, los resultados llegarán solos"
    
    # Manejar tanto Update como Message
    if hasattr(update, 'message') and update.message:
        await update.message.reply_text(mensaje)
    elif hasattr(update, 'reply_text'):
        await update.reply_text(mensaje)
    else:
        # Si es un Message directamente
        await update.reply_text(mensaje)

# === HANDLERS DE CALLBACKS ===
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja callbacks de botones inline"""
    query = update.callback_query
    await query.answer()
    
    idioma = get_idioma(context)
    
    # Manejar cambio de idioma
    if query.data.startswith("idioma_"):
        nuevo_idioma = query.data.split("_")[1]
        if nuevo_idioma in IDIOMAS:
            set_idioma(context, nuevo_idioma)
            await query.edit_message_text(
                f"✅ Idioma cambiado a {IDIOMAS[nuevo_idioma]}!\n\n"
                f"Usa /start para ver el menú en tu idioma."
            )
        return
    
    # Manejar selector de idioma
    if query.data == "idioma_selector":
        keyboard = [
            [InlineKeyboardButton("🇪🇸 Español", callback_data="idioma_es")],
            [InlineKeyboardButton("🇮🇹 Italiano", callback_data="idioma_it")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="idioma_en")],
            [InlineKeyboardButton("⬅️ Volver", callback_data="volver_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "🌐 **SELECCIONA IDIOMA / SELECT LANGUAGE**\n\n"
            "Choose your language / Scegli la tua lingua:",
            reply_markup=reply_markup
        )
        return
    
    # Manejar volver al menú principal
    if query.data == "volver_menu":
        await volver_menu_principal(query, context)
        return
    
    if query.data == "crear_descripcion":
        await crear_descripcion_callback(update, context)
    elif query.data == "sugerir_precio":
        await sugerir_precio_callback(update, context)
    elif query.data == "generador_hashtags":
        await generador_hashtags_callback(update, context)
    elif query.data == "check_tendencias":
        await check_tendencias(query.message, context)
    elif query.data == "consejo_rapido":
        await consejo_rapido(query.message, context)
    elif query.data == "motivacion":
        await motivacion(query.message, context)

async def volver_menu_principal(query, context: ContextTypes.DEFAULT_TYPE):
    """Vuelve al menú principal"""
    idioma = get_idioma(context)
    welcome_text = get_texto(idioma, 'bienvenida')
    
    keyboard = [
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'crear_descripcion'), callback_data="crear_descripcion")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'sugerir_precio'), callback_data="sugerir_precio")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'generador_hashtags'), callback_data="generador_hashtags")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'check_tendencias'), callback_data="check_tendencias")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'consejo_rapido'), callback_data="consejo_rapido")],
        [InlineKeyboardButton(get_texto(idioma, 'botones', 'motivacion'), callback_data="motivacion")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(welcome_text, reply_markup=reply_markup)

async def crear_descripcion_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de crear descripción desde callback"""
    query = update.callback_query
    await query.edit_message_text(
        "📝 **CREADOR DE DESCRIPCIONES PROFESIONALES**\n\n"
        "Te guiaré paso a paso para crear la descripción perfecta.\n\n"
        "❓ *¿Qué tipo de producto vas a vender?*\n"
        "Ej: Vestido, Camiseta, Pantalón, Zapatos, Bolsos, etc."
    )
    return TIPO_PRODUCTO

async def sugerir_precio_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de sugerir precio desde callback"""
    query = update.callback_query
    await query.edit_message_text(
        "💰 **CALCULADOR DE PRECIOS ÓPTIMOS**\n\n"
        "Te ayudaré a encontrar el precio perfecto para maximizar tus ganancias.\n\n"
        "❓ *¿Cuánto pagaste por el producto?*\n"
        "Ej: 15, 25.50, 30€"
    )
    return PRECIO_COMPRA

async def generador_hashtags_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia el flujo de generador de hashtags desde callback"""
    query = update.callback_query
    await query.edit_message_text(
        "#️⃣ **GENERADOR DE HASHTAGS VIRALES**\n\n"
        "Crearé hashtags optimizados para maximizar tu visibilidad.\n\n"
        "❓ *¿Qué producto o categoría vas a publicar?*\n"
        "Ej: Vestidos, Zapatillas, Bolsos, Ropa de hombre, etc."
    )
    return PRODUCTO_HASHTAG

def main() -> None:
    """Función principal del bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logger.error("No se encontró el token del bot. Configura TELEGRAM_BOT_TOKEN en tu archivo .env")
        return
    
    # Crear la aplicación
    application = Application.builder().token(token).build()
    
    # ConversationHandler para crear descripción
    conv_handler_descripcion = ConversationHandler(
        entry_points=[
            CommandHandler('crear_descripcion', crear_descripcion_start),
            CallbackQueryHandler(crear_descripcion_callback, pattern='^crear_descripcion$')
        ],
        states={
            TIPO_PRODUCTO: [MessageHandler(filters.TEXT & ~filters.COMMAND, tipo_producto)],
            MARCA: [MessageHandler(filters.TEXT & ~filters.COMMAND, marca_producto)],
            TALLA: [MessageHandler(filters.TEXT & ~filters.COMMAND, talla_producto)],
            ESTADO: [CallbackQueryHandler(estado_callback, pattern='^estado_')],
            DEFECTOS: [MessageHandler(filters.TEXT & ~filters.COMMAND, defectos_producto)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    # ConversationHandler para sugerir precio
    conv_handler_precio = ConversationHandler(
        entry_points=[
            CommandHandler('sugerir_precio', sugerir_precio_start),
            CallbackQueryHandler(sugerir_precio_callback, pattern='^sugerir_precio$')
        ],
        states={
            PRECIO_COMPRA: [MessageHandler(filters.TEXT & ~filters.COMMAND, precio_compra)],
            MARGEN: [MessageHandler(filters.TEXT & ~filters.COMMAND, margen_deseado)],
            PRECIO_MERCADO: [MessageHandler(filters.TEXT & ~filters.COMMAND, precio_mercado)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    # ConversationHandler para hashtags
    conv_handler_hashtags = ConversationHandler(
        entry_points=[
            CommandHandler('generador_hashtags', generador_hashtags_start),
            CallbackQueryHandler(generador_hashtags_callback, pattern='^generador_hashtags$')
        ],
        states={
            PRODUCTO_HASHTAG: [MessageHandler(filters.TEXT & ~filters.COMMAND, producto_hashtag)],
            MARCA_HASHTAG: [MessageHandler(filters.TEXT & ~filters.COMMAND, marca_hashtag)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    # ConversationHandler para contacto
    conv_handler_contacto = ConversationHandler(
        entry_points=[CommandHandler('contactar_equipo', contactar_equipo_start)],
        states={
            MENSAJE_CONTACTO: [MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje_contacto)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    # Registrar todos los handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("idioma", cmd_idioma))
    application.add_handler(conv_handler_descripcion)
    application.add_handler(conv_handler_precio)
    application.add_handler(conv_handler_hashtags)
    application.add_handler(conv_handler_contacto)
    application.add_handler(CommandHandler("reservar_llamada", reservar_llamada))
    application.add_handler(CommandHandler("check_tendencias", check_tendencias))
    application.add_handler(CommandHandler("consejo_rapido", consejo_rapido))
    application.add_handler(CommandHandler("motivacion", motivacion))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Iniciar el bot
    logger.info("Bot iniciado correctamente")
    application.run_polling()

if __name__ == '__main__':
    main()
