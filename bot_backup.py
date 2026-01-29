#!/usr/bin/env python3
"""
Bot de Telegram para Vendedores - Asistente de Negocio Profesional
Desarrollado para optimizar ventas en Vinted y plataformas similares
"""

import logging
import os
import random
from typing import Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove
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

# Configuración
load_dotenv()
openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Estados de conversación
TIPO_PRODUCTO, MARCA, ESTADO, PRECIO, DETALLES = range(5)

# Sistema de idiomas
IDIOMAS = {
    'es': 'Español',
    'it': 'Italiano', 
    'en': 'English'
}

# Textos traducidos
TEXTOS = {
    'es': {
        'bienvenida': """🔥 **RESELLING BOT – PANEL PRINCIPAL**

Optimiza tus ventas con herramientas inteligentes.
Selecciona una acción 👇

━━━━━━━━━━━━━━━━━━""",
        'botones': {
            'crear_descripcion': '📝 Crear Descripción',
            'sugerir_precio': '💰 Sugerir Precio',
            'generar_hashtags': '#️⃣ Generar Hashtags',
            'ver_tendencias': '📊 Ver Tendencias',
            'consejo_rapido': '💡 Consejo Rápido',
            'motivacion': '🔥 Motivación',
            'cambiar_idioma': '🌍 Cambiar Idioma',
            'volver': '⬅️ Volver'
        },
        'descripcion': {
            'titulo': '📝 **CREAR DESCRIPCIÓN**',
            'texto': """Envía los datos del producto:
• Tipo
• Marca
• Estado
• Precio
• Detalles clave

━━━━━━━━━━━━━━━━━━""",
            'tipo_pregunta': '❓ *Tipo de producto:*',
            'marca_pregunta': '❓ *Marca del producto:*',
            'estado_pregunta': '❓ *Estado del producto:*',
            'precio_pregunta': '❓ *Precio del producto:*',
            'detalles_pregunta': '❓ *Detalles clave:*'
        },
        'precio': {
            'titulo': '💰 **SUGERIR PRECIO**',
            'texto': """Calcula el precio óptimo basado en:
• Costo original
• Estado del producto
• Demanda del mercado
• Margen de ganancia

━━━━━━━━━━━━━━━━━━""",
            'pregunta': '❓ *Costo del producto:*'
        },
        'hashtags': {
            'titulo': '#️⃣ **GENERAR HASHTAGS**',
            'texto': """Crea hashtags efectivos para:
• Mayor visibilidad
• Alcance orgánico
• Público objetivo
• Tendencias actuales

━━━━━━━━━━━━━━━━━━""",
            'pregunta': '❓ *Categoría del producto:*'
        },
        'tendencias': {
            'titulo': '📊 **VER TENDENCIAS**',
            'texto': """Análisis en tiempo real de:
• Marcas populares
• Productos en demanda
• Precios del mercado
• Insights clave

━━━━━━━━━━━━━━━━━━"""
        },
        'consejo': {
            'titulo': '💡 **CONSEJO RÁPIDO**',
            'texto': """Tips expertos para:
• Mejorar fotos
• Escribir descripciones
• Fijar precios
• Aumentar ventas

━━━━━━━━━━━━━━━━━━"""
        },
        'motivacion': {
            'titulo': '🔥 **MOTIVACIÓN**',
            'texto': """Dosis diaria de:
• Inspiración
• Estrategias
• Mentalidad
• Éxito

━━━━━━━━━━━━━━━━━━"""
        },
        'idioma': {
            'titulo': '🌍 **CAMBIAR IDIOMA**',
            'texto': """Selecciona tu idioma preferido:

━━━━━━━━━━━━━━━━━━"""
        },
        'mensajes': {
            'cancelado': '❌ Operación cancelada',
            'completado': '✅ Proceso completado',
            'error': '❌ Error en el proceso'
        }
    },
    'it': {
        'bienvenida': """🔥 **RESELLING BOT – PANNELLO PRINCIPALE**

Ottimizza le tue vendite con strumenti intelligenti.
Seleziona un'azione 👇

━━━━━━━━━━━━━━━━━━""",
        'botones': {
            'crear_descripcion': '📝 Crea Descrizione',
            'sugerir_precio': '💰 Suggerisci Prezzo',
            'generar_hashtags': '#️⃣ Genera Hashtag',
            'ver_tendencias': '📊 Visualizza Tendenze',
            'consejo_rapido': '💡 Consiglio Veloce',
            'motivacion': '🔥 Motivazione',
            'cambiar_idioma': '🌍 Cambia Lingua',
            'volver': '⬅️ Torna indietro'
        },
        'descripcion': {
            'titulo': '📝 **CREA DESCRIZIONE**',
            'texto': """Invia i dati del prodotto:
• Tipo
• Marca
• Stato
• Prezzo
• Dettagli chiave

━━━━━━━━━━━━━━━━━━""",
            'tipo_pregunta': '❓ *Tipo di prodotto:*',
            'marca_pregunta': '❓ *Marca del prodotto:*',
            'estado_pregunta': '❓ *Stato del prodotto:*',
            'precio_pregunta': '❓ *Prezzo del prodotto:*',
            'detalles_pregunta': '❓ *Dettagli chiave:*'
        },
        'precio': {
            'titulo': '💰 **SUGGERISCI PREZZO**',
            'texto': """Calcola il prezzo ottimale basato su:
• Costo originale
• Stato del prodotto
• Domanda di mercato
• Margine di guadagno

━━━━━━━━━━━━━━━━━━""",
            'pregunta': '❓ *Costo del prodotto:*'
        },
        'hashtags': {
            'titulo': '#️⃣ **GENERA HASHTAG**',
            'texto': """Crea hashtag efficaci per:
• Maggiore visibilità
• Reach organico
• Pubblico target
• Tendenze attuali

━━━━━━━━━━━━━━━━━━""",
            'pregunta': '❓ *Categoria del prodotto:*'
        },
        'tendencias': {
            'titulo': '📊 **VISUALIZZA TENDENZE**',
            'texto': """Analisi in tempo reale di:
• Marche popolari
• Prodotti richiesti
• Prezzi di mercato
• Insight chiave

━━━━━━━━━━━━━━━━━━"""
        },
        'consejo': {
            'titulo': '💡 **CONSIGLIO VELOCE**',
            'texto': """Consigli esperti per:
• Migliorare foto
• Scrivere descrizioni
• Stabilire prezzi
• Aumentare vendite

━━━━━━━━━━━━━━━━━━"""
        },
        'motivacion': {
            'titulo': '🔥 **MOTIVAZIONE**',
            'texto': """Dose giornaliera di:
• Ispirazione
• Strategie
• Mentalità
• Successo

━━━━━━━━━━━━━━━━━━"""
        },
        'idioma': {
            'titulo': '🌍 **CAMBIA LINGUA**',
            'texto': """Seleziona la tua lingua preferita:

━━━━━━━━━━━━━━━━━━"""
        },
        'mensajes': {
            'cancelado': '❌ Operazione annullata',
            'completado': '✅ Processo completato',
            'error': '❌ Errore nel processo'
        }
    },
    'en': {
        'bienvenida': """🔥 **RESELLING BOT – MAIN PANEL**

Optimize your sales with smart tools.
Select an action 👇

━━━━━━━━━━━━━━━━━━""",
        'botones': {
            'crear_descripcion': '📝 Create Description',
            'sugerir_precio': '💰 Suggest Price',
            'generar_hashtags': '#️⃣ Generate Hashtags',
            'ver_tendencias': '📊 View Trends',
            'consejo_rapido': '💡 Quick Tip',
            'motivacion': '🔥 Motivation',
            'cambiar_idioma': '🌍 Change Language',
            'volver': '⬅️ Go Back'
        },
        'descripcion': {
            'titulo': '📝 **CREATE DESCRIPTION**',
            'texto': """Send product data:
• Type
• Brand
• Condition
• Price
• Key details

━━━━━━━━━━━━━━━━━━""",
            'tipo_pregunta': '❓ *Product type:*',
            'marca_pregunta': '❓ *Product brand:*',
            'estado_pregunta': '❓ *Product condition:*',
            'precio_pregunta': '❓ *Product price:*',
            'detalles_pregunta': '❓ *Key details:*'
        },
        'precio': {
            'titulo': '💰 **SUGGEST PRICE**',
            'texto': """Calculate optimal price based on:
• Original cost
• Product condition
• Market demand
• Profit margin

━━━━━━━━━━━━━━━━━━""",
            'pregunta': '❓ *Product cost:*'
        },
        'hashtags': {
            'titulo': '#️⃣ **GENERATE HASHTAGS**',
            'texto': """Create effective hashtags for:
• More visibility
• Organic reach
• Target audience
• Current trends

━━━━━━━━━━━━━━━━━━""",
            'pregunta': '❓ *Product category:*'
        },
        'tendencias': {
            'titulo': '📊 **VIEW TRENDS**',
            'texto': """Real-time analysis of:
• Popular brands
• In-demand products
• Market prices
• Key insights

━━━━━━━━━━━━━━━━━━"""
        },
        'consejo': {
            'titulo': '💡 **QUICK TIP**',
            'texto': """Expert tips for:
• Better photos
• Writing descriptions
• Setting prices
• Increasing sales

━━━━━━━━━━━━━━━━━━"""
        },
        'motivacion': {
            'titulo': '🔥 **MOTIVATION**',
            'texto': """Daily dose of:
• Inspiration
• Strategies
• Mindset
• Success

━━━━━━━━━━━━━━━━━━"""
        },
        'idioma': {
            'titulo': '🌍 **CHANGE LANGUAGE**',
            'texto': """Select your preferred language:

━━━━━━━━━━━━━━━━━━"""
        },
        'mensajes': {
            'cancelado': '❌ Operation cancelled',
            'completado': '✅ Process completed',
            'error': '❌ Process error'
        }
    }
}

# Datos para funciones
MARCAS_TENDENCIA = ["Zara", "Mango", "H&M", "Bershka", "Stradivarius"]
PRODUCTOS_TENDENCIA = ["Dresses", "Jeans", "T-shirts", "Sneakers", "Bags"]
CONSEJOS_VENTAS = [
    "📸 Natural light photos sell 50% faster",
    "💰 Round prices (19€) build more trust",
    "📝 Short descriptions convert better",
    "🏷️ Include brand and size in title"
]
FRASES_MOTIVACION = [
    "🎯 Success is consistent small actions",
    "💪 Every listing is an opportunity",
    "🚀 Today's discipline is tomorrow's freedom",
    "📈 Results don't lie: focus on process"
]
HASHTAGS_BASE = ["#vinted", "#secondhand", "#resale", "#fashion", "#outfit"]

HASHTAGS_MARCAS = {
    'default': ['#brand', '#style'],
    'zara': ['#zara', '#zarawoman', '#zaraman'],
    'mango': ['#mango', '#mangowoman'],
    'h&m': ['#hm', '#h&m'],
    'bershka': ['#bershka'],
    'pull&bear': ['#pullandbear'],
    'stradivarius': ['#stradivarius']
}

# Clases y utilidades
class LanguageManager:
    """Gestor de idiomas del bot"""
    
    @staticmethod
    def get_idioma(context: ContextTypes.DEFAULT_TYPE) -> str:
        """Obtiene el idioma del usuario desde el contexto"""
        user_id = context._user_id
        bot_data = context.bot_data
        
        if 'user_languages' not in bot_data:
            bot_data['user_languages'] = {}
        
        return bot_data['user_languages'].get(user_id, 'es')
    
    @staticmethod
    def set_idioma(context: ContextTypes.DEFAULT_TYPE, idioma: str):
        """Establece el idioma del usuario"""
        user_id = context._user_id
        bot_data = context.bot_data
        
        if 'user_languages' not in bot_data:
            bot_data['user_languages'] = {}
        
        bot_data['user_languages'][user_id] = idioma
    
    @staticmethod
    def get_texto(idioma: str, clave: str, subclave: str = None):
        """Obtiene texto traducido"""
        if subclave:
            return TEXTOS[idioma][clave][subclave]
        return TEXTOS[idioma][clave]

class MenuManager:
    """Gestor de menús y botones"""
    
    @staticmethod
    def get_menu_principal(idioma: str):
        """Genera el menú principal según el idioma"""
        return [
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'crear_descripcion'), callback_data="create_description")],
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'sugerir_precio'), callback_data="suggest_price")],
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'generar_hashtags'), callback_data="generate_hashtags")],
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'ver_tendencias'), callback_data="view_trends")],
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'consejo_rapido'), callback_data="quick_tip")],
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'motivacion'), callback_data="motivation")],
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'cambiar_idioma'), callback_data="change_language")]
        ]
    
    @staticmethod
    def get_submenu_descripcion(idioma: str):
        """Genera el submenú de crear descripción"""
        if idioma == 'es':
            return [
                [InlineKeyboardButton("📝 Ropa y Accesorios", callback_data="desc_ropa")],
                [InlineKeyboardButton("👟 Calzado", callback_data="desc_calzado")],
                [InlineKeyboardButton("👜 Bolsos y Carteras", callback_data="desc_bolsos")],
                [InlineKeyboardButton("👕 Ropa Interior", callback_data="desc_interior")],
                [InlineKeyboardButton("🧥 Abrigos y Chaquetas", callback_data="desc_abrigos")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")]
            ]
        elif idioma == 'it':
            return [
                [InlineKeyboardButton("📝 Abbigliamento e Accessori", callback_data="desc_ropa")],
                [InlineKeyboardButton("👟 Scarpe", callback_data="desc_calzado")],
                [InlineKeyboardButton("👜 Borse e Portafogli", callback_data="desc_bolsos")],
                [InlineKeyboardButton("👕 Intimo", callback_data="desc_interior")],
                [InlineKeyboardButton("🧥 Giacche e Cappotti", callback_data="desc_abrigos")],
                [InlineKeyboardButton("⬅️ Torna indietro", callback_data="back_to_menu")]
            ]
        else:  # inglés
            return [
                [InlineKeyboardButton("📝 Clothing & Accessories", callback_data="desc_ropa")],
                [InlineKeyboardButton("👟 Shoes", callback_data="desc_calzado")],
                [InlineKeyboardButton("👜 Bags & Wallets", callback_data="desc_bolsos")],
                [InlineKeyboardButton("👕 Underwear", callback_data="desc_interior")],
                [InlineKeyboardButton("🧥 Coats & Jackets", callback_data="desc_abrigos")],
                [InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")]
            ]
    
    @staticmethod
    def get_submenu_precio(idioma: str):
        """Genera el submenú de sugerir precio"""
        if idioma == 'es':
            return [
                [InlineKeyboardButton("💰 Ropa de Día", callback_data="precio_ropa_dia")],
                [InlineKeyboardButton("👗 Ropa de Noche", callback_data="precio_ropa_noche")],
                [InlineKeyboardButton("👟 Calzado Deportivo", callback_data="precio_calzado_dep")],
                [InlineKeyboardButton("👟 Calzado Formal", callback_data="precio_calzado_formal")],
                [InlineKeyboardButton("👜 Bolsos de Marca", callback_data="precio_bolsos_marca")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")]
            ]
        elif idioma == 'it':
            return [
                [InlineKeyboardButton("💰 Abbigliamento da Giorno", callback_data="precio_ropa_dia")],
                [InlineKeyboardButton("👗 Abbigliamento da Sera", callback_data="precio_ropa_noche")],
                [InlineKeyboardButton("👟 Scarpe Sportive", callback_data="precio_calzado_dep")],
                [InlineKeyboardButton("👟 Scarpe Formali", callback_data="precio_calzado_formal")],
                [InlineKeyboardButton("👜 Borse di Marca", callback_data="precio_bolsos_marca")],
                [InlineKeyboardButton("⬅️ Torna indietro", callback_data="back_to_menu")]
            ]
        else:  # inglés
            return [
                [InlineKeyboardButton("💰 Day Wear", callback_data="precio_ropa_dia")],
                [InlineKeyboardButton("👗 Night Wear", callback_data="precio_ropa_noche")],
                [InlineKeyboardButton("👟 Sports Shoes", callback_data="precio_calzado_dep")],
                [InlineKeyboardButton("👟 Formal Shoes", callback_data="precio_calzado_formal")],
                [InlineKeyboardButton("👜 Brand Bags", callback_data="precio_bolsos_marca")],
                [InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")]
            ]
    
    @staticmethod
    def get_submenu_hashtags(idioma: str):
        """Genera el submenú de generar hashtags"""
        if idioma == 'es':
            return [
                [InlineKeyboardButton("#️⃣ Ropa Mujer", callback_data="hashtags_mujer")],
                [InlineKeyboardButton("#️⃣ Ropa Hombre", callback_data="hashtags_hombre")],
                [InlineKeyboardButton("#️⃣ Ropa Niño", callback_data="hashtags_nino")],
                [InlineKeyboardButton("#️⃣ Calzado", callback_data="hashtags_calzado")],
                [InlineKeyboardButton("#️⃣ Accesorios", callback_data="hashtags_accesorios")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")]
            ]
        elif idioma == 'it':
            return [
                [InlineKeyboardButton("#️⃣ Abbigliamento Donna", callback_data="hashtags_mujer")],
                [InlineKeyboardButton("#️⃣ Abbigliamento Uomo", callback_data="hashtags_hombre")],
                [InlineKeyboardButton("#️⃣ Abbigliamento Bambino", callback_data="hashtags_nino")],
                [InlineKeyboardButton("#️⃣ Scarpe", callback_data="hashtags_calzado")],
                [InlineKeyboardButton("#️⃣ Accessori", callback_data="hashtags_accesorios")],
                [InlineKeyboardButton("⬅️ Torna indietro", callback_data="back_to_menu")]
            ]
        else:  # inglés
            return [
                [InlineKeyboardButton("#️⃣ Women's Clothing", callback_data="hashtags_mujer")],
                [InlineKeyboardButton("#️⃣ Men's Clothing", callback_data="hashtags_hombre")],
                [InlineKeyboardButton("#️⃣ Kids' Clothing", callback_data="hashtags_nino")],
                [InlineKeyboardButton("#️⃣ Shoes", callback_data="hashtags_calzado")],
                [InlineKeyboardButton("#️⃣ Accessories", callback_data="hashtags_accesorios")],
                [InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")]
            ]
    
    @staticmethod
    def get_submenu_tendencias(idioma: str):
        """Genera el submenú de tendencias"""
        if idioma == 'es':
            return [
                [InlineKeyboardButton("📊 Marcas Trending", callback_data="trends_marcas")],
                [InlineKeyboardButton("🔥 Productos Populares", callback_data="trends_productos")],
                [InlineKeyboardButton("📈 Precios del Mercado", callback_data="trends_precios")],
                [InlineKeyboardButton("🌟 Estilos de Temporada", callback_data="trends_estilos")],
                [InlineKeyboardButton("💡 Tips de Venta", callback_data="trends_tips")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")]
            ]
        elif idioma == 'it':
            return [
                [InlineKeyboardButton("📊 Marche Trending", callback_data="trends_marcas")],
                [InlineKeyboardButton("🔥 Prodotti Popolari", callback_data="trends_productos")],
                [InlineKeyboardButton("📈 Prezzi di Mercato", callback_data="trends_precios")],
                [InlineKeyboardButton("🌟 Stili di Stagione", callback_data="trends_estilos")],
                [InlineKeyboardButton("💡 Consigli Vendita", callback_data="trends_tips")],
                [InlineKeyboardButton("⬅️ Torna indietro", callback_data="back_to_menu")]
            ]
        else:  # inglés
            return [
                [InlineKeyboardButton("📊 Trending Brands", callback_data="trends_marcas")],
                [InlineKeyboardButton("🔥 Popular Products", callback_data="trends_productos")],
                [InlineKeyboardButton("📈 Market Prices", callback_data="trends_precios")],
                [InlineKeyboardButton("🌟 Seasonal Styles", callback_data="trends_estilos")],
                [InlineKeyboardButton("💡 Sales Tips", callback_data="trends_tips")],
                [InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")]
            ]
    
    @staticmethod
    def get_submenu_consejo(idioma: str):
        """Genera el submenú de consejos rápidos"""
        if idioma == 'es':
            return [
                [InlineKeyboardButton("📸 Tips para Fotos", callback_data="consejo_fotos")],
                [InlineKeyboardButton("📝 Escribir Descripciones", callback_data="consejo_descripciones")],
                [InlineKeyboardButton("💰 Fijar Precios", callback_data="consejo_precios")],
                [InlineKeyboardButton("🚀 Optimizar Publicaciones", callback_data="consejo_optimizar")],
                [InlineKeyboardButton("⭐ Mejorar Valoración", callback_data="consejo_valoracion")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")]
            ]
        elif idioma == 'it':
            return [
                [InlineKeyboardButton("📸 Consigli Foto", callback_data="consejo_fotos")],
                [InlineKeyboardButton("📝 Scrivere Descrizioni", callback_data="consejo_descripciones")],
                [InlineKeyboardButton("💰 Stabilire Prezzi", callback_data="consejo_precios")],
                [InlineKeyboardButton("🚀 Ottimizzare Pubblicazioni", callback_data="consejo_optimizar")],
                [InlineKeyboardButton("⭐ Migliorare Valutazione", callback_data="consejo_valoracion")],
                [InlineKeyboardButton("⬅️ Torna indietro", callback_data="back_to_menu")]
            ]
        else:  # inglés
            return [
                [InlineKeyboardButton("📸 Photo Tips", callback_data="consejo_fotos")],
                [InlineKeyboardButton("📝 Write Descriptions", callback_data="consejo_descripciones")],
                [InlineKeyboardButton("💰 Set Prices", callback_data="consejo_precios")],
                [InlineKeyboardButton("🚀 Optimize Listings", callback_data="consejo_optimizar")],
                [InlineKeyboardButton("⭐ Improve Rating", callback_data="consejo_valoracion")],
                [InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")]
            ]
    
    @staticmethod
    def get_submenu_motivacion(idioma: str):
        """Genera el submenú de motivación"""
        if idioma == 'es':
            return [
                [InlineKeyboardButton("🎯 Frases Diarias", callback_data="motivacion_frases")],
                [InlineKeyboardButton("💪 Mentalidad de Vendedor", callback_data="motivacion_mentalidad")],
                [InlineKeyboardButton("📈 Estrategias de Éxito", callback_data="motivacion_estrategias")],
                [InlineKeyboardButton("🏆 Historias de Éxito", callback_data="motivacion_historias")],
                [InlineKeyboardButton("🌟 Tips de Productividad", callback_data="motivacion_productividad")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")]
            ]
        elif idioma == 'it':
            return [
                [InlineKeyboardButton("🎯 Frasi Giornaliere", callback_data="motivacion_frases")],
                [InlineKeyboardButton("💪 Mentalità Venditore", callback_data="motivacion_mentalidad")],
                [InlineKeyboardButton("📈 Strategie Successo", callback_data="motivacion_estrategias")],
                [InlineKeyboardButton("🏆 Storie Successo", callback_data="motivacion_historias")],
                [InlineKeyboardButton("🌟 Consigli Produttività", callback_data="motivacion_productividad")],
                [InlineKeyboardButton("⬅️ Torna indietro", callback_data="back_to_menu")]
            ]
        else:  # inglés
            return [
                [InlineKeyboardButton("🎯 Daily Quotes", callback_data="motivacion_frases")],
                [InlineKeyboardButton("💪 Seller Mindset", callback_data="motivacion_mentalidad")],
                [InlineKeyboardButton("📈 Success Strategies", callback_data="motivacion_estrategias")],
                [InlineKeyboardButton("🏆 Success Stories", callback_data="motivacion_historias")],
                [InlineKeyboardButton("🌟 Productivity Tips", callback_data="motivacion_productividad")],
                [InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")]
            ]
    
    @staticmethod
    def get_selector_idioma():
        """Genera el selector de idioma"""
        return [
            [InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es")],
            [InlineKeyboardButton("🇮🇹 Italiano", callback_data="lang_it")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
            [InlineKeyboardButton(LanguageManager.get_texto('es', 'botones', 'volver'), callback_data="back_to_menu")]
        ]
    
    @staticmethod
    def get_botones_volver(idioma: str):
        """Genera botones de volver"""
        return [
            [InlineKeyboardButton(LanguageManager.get_texto(idioma, 'botones', 'volver'), callback_data="back_to_menu")]
        ]

# Variables globales para almacenamiento temporal
user_data = {}

# Mensaje handler para respuestas de usuario
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja mensajes de texto durante las conversaciones"""
    user_id = update.message.from_user.id
    texto = update.message.text
    
    if user_id not in user_data:
        return
    
    data = user_data[user_id]
    idioma = LanguageManager.get_idioma(context)
    
    if data['function'] == 'crear_descripcion':
        await handle_descripcion_conversation(update, context, user_id, texto, idioma, data)
    elif data['function'] == 'sugerir_precio':
        await handle_precio_conversation(update, context, user_id, texto, idioma, data)
    elif data['function'] == 'generar_hashtags':
        await handle_hashtags_conversation(update, context, user_id, texto, idioma, data)

async def handle_descripcion_conversation(update, context, user_id, texto, idioma, data):
    """Maneja la conversación para crear descripción"""
    step = data['step']
    categoria = data.get('categoria', 'ropa')
    
    if step == 1:
        # Guardar tipo de producto
        user_data[user_id]['producto'] = texto
        user_data[user_id]['step'] = 2
        
        if idioma == 'es':
            pregunta = f"✅ **Producto guardado:** {texto}\n\n❓ *¿Qué marca es?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: Zara, Mango, H&M, etc."
        elif idioma == 'it':
            pregunta = f"✅ **Prodotto salvato:** {texto}\n\n❓ *Che marca è?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Zara, Mango, H&M, ecc."
        else:  # inglés
            pregunta = f"✅ **Product saved:** {texto}\n\n❓ *What brand is it?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Zara, Mango, H&M, etc."
        
        botones = MenuManager.get_botones_volver(idioma)
        reply_markup = InlineKeyboardMarkup(botones)
        
        await update.message.reply_text(pregunta, reply_markup=reply_markup)
    
    elif step == 2:
        # Guardar marca
        user_data[user_id]['marca'] = texto
        user_data[user_id]['step'] = 3
        
        if idioma == 'es':
            pregunta = f"✅ **Marca guardada:** {texto}\n\n❓ *¿Qué talla es?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: S, M, L, XL, 38, 40, etc."
        elif idioma == 'it':
            pregunta = f"✅ **Marca salvata:** {texto}\n\n❓ *Che taglia è?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: S, M, L, XL, 38, 40, ecc."
        else:  # inglés
            pregunta = f"✅ **Brand saved:** {texto}\n\n❓ *What size is it?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: S, M, L, XL, 38, 40, etc."
        
        botones = MenuManager.get_botones_volver(idioma)
        reply_markup = InlineKeyboardMarkup(botones)
        
        await update.message.reply_text(pregunta, reply_markup=reply_markup)
    
    elif step == 3:
        # Guardar talla
        user_data[user_id]['talla'] = texto
        user_data[user_id]['step'] = 4
        
        if idioma == 'es':
            pregunta = f"✅ **Talla guardada:** {texto}\n\n❓ *¿En qué estado está?*\n━━━━━━━━━━━━━━━━━━\n💡 Opciones:\n• Nuevo sin etiquetas\n• Como nuevo\n• Buen estado\n• Aceptable"
        elif idioma == 'it':
            pregunta = f"✅ **Taglia salvata:** {texto}\n\n❓ *In che stato è?*\n━━━━━━━━━━━━━━━━━━\n💡 Opzioni:\n• Nuovo senza etichette\n• Come nuovo\n• Buono stato\n• Accettabile"
        else:  # inglés
            pregunta = f"✅ **Size saved:** {texto}\n\n❓ *What condition is it in?*\n━━━━━━━━━━━━━━━━━━\n💡 Options:\n• New without tags\n• Like new\n• Good condition\n• Acceptable"
        
        botones = MenuManager.get_botones_volver(idioma)
        reply_markup = InlineKeyboardMarkup(botones)
        
        await update.message.reply_text(pregunta, reply_markup=reply_markup)
    
    elif step == 4:
        # Guardar estado y generar descripción
        user_data[user_id]['estado'] = texto
        
        # Generar descripción personalizada
        producto = user_data[user_id]['producto']
        marca = user_data[user_id]['marca']
        talla = user_data[user_id]['talla']
        estado = user_data[user_id]['estado']
        
        if idioma == 'es':
            descripcion = f"""✨ **¡DESCRIPCIÓN PROFESIONAL GENERADA!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Marca:** {marca}
📏 **Talla:** {talla}
🎨 **Color:** [Especificar color]
🌟 **Estado:** {estado}

📝 **Descripción:**
Increíble {producto} de {marca}. Perfecto para cualquier ocasión, combina estilo y comodidad.

💎 **Características:**
• Material de alta calidad
• Diseño atemporal y versátil
• Perfecto para combinar con múltiples looks
• Ideal para la temporada actual

📦 **Detalles adicionales:**
• Sin defectos visibles
• Cuidado según instrucciones del fabricante
• Proviene de ambiente libre de humo
• {estado}

🚀 **Ideal para:** Uso diario, trabajo, eventos especiales

💰 **Precio negociable para ventas serias**

#vinted #{marca.lower()} #{producto.lower().replace(' ', '')} #moda #segundamano

━━━━━━━━━━━━━━━━━━

🎯 *Copia y pega esta descripción en tu publicación de Vinted*"""
        elif idioma == 'it':
            descripcion = f"""✨ **¡DESCRIZIONE PROFESSIONALE GENERATA!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Marca:** {marca}
📏 **Taglia:** {talla}
🎨 **Colore:** [Specificare colore]
🌟 **Stato:** {estado}

📝 **Descrizione:**
Incredibile {producto} di {marca}. Perfetto per qualsiasi occasione, combina stile e comfort.

💎 **Caratteristiche:**
• Materiale di alta qualità
• Design senza tempo e versatile
• Perfetto da abbinare con molteplici look
• Ideale per la stagione attuale

📦 **Dettagli aggiuntivi:**
• Nessun difetto visibile
• Cura secondo istruzioni del produttore
• Proviene da ambiente senza umidità
• {estado}

🚀 **Ideale per:** Uso quotidiano, lavoro, eventi speciali

💰 **Prezzo negoziabile per vendite serie**

#vinted #{marca.lower()} #{producto.lower().replace(' ', '')} #moda #secondamano

━━━━━━━━━━━━━━━━━━

🎯 *Copia e incolla questa descrizione nella tua pubblicazione Vinted*"""
        else:  # inglés
            descripcion = f"""✨ **PROFESSIONAL DESCRIPTION GENERATED!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Brand:** {marca}
📏 **Size:** {talla}
🎨 **Color:** [Specify color]
🌟 **Condition:** {estado}

📝 **Description:**
Incredible {producto} from {marca}. Perfect for any occasion, combines style and comfort.

💎 **Features:**
• High quality material
• Timeless and versatile design
• Perfect to combine with multiple looks
• Ideal for the current season

📦 **Additional details:**
• No visible defects
• Care according to manufacturer instructions
• Comes from smoke-free environment
• {estado}

🚀 **Ideal for:** Daily use, work, special events

💰 **Price negotiable for serious sales**

#vinted #{marca.lower()} #{producto.lower().replace(' ', '')} #fashion #secondhand

━━━━━━━━━━━━━━━━━━

🎯 *Copy and paste this description in your Vinted listing*"""
        
        botones = MenuManager.get_botones_volver(idioma)
        reply_markup = InlineKeyboardMarkup(botones)
        
        await update.message.reply_text(descripcion, reply_markup=reply_markup)
        
        # Limpiar datos del usuario
        del user_data[user_id]

async def handle_precio_conversation(update, context, user_id, texto, idioma, data):
    """Maneja la conversación para sugerir precio"""
    try:
        precio_compra = float(texto.replace('€', '').replace('$', '').strip())
        user_data[user_id]['precio_compra'] = precio_compra
        user_data[user_id]['step'] = 2
        
        # Calcular precio sugerido
        precio_venta = precio_compra * 1.5  # 50% de margen
        precio_final = round(precio_venta, -1)  # Redondear a 10
        
        if idioma == 'es':
            mensaje = f"""💰 **¡PRECIO ÓPTIMO CALCULADO!** 💰

━━━━━━━━━━━━━━━━━━

💵 Precio de compra: {precio_compra}€
📈 Precio sugerido: {precio_final}€
💰 Margen: {precio_final - precio_compra}€ ({((precio_final - precio_compra) / precio_compra * 100):.0f}%)

━━━━━━━━━━━━━━━━━━

💡 *Este precio maximiza tus ganancias manteniendo competitividad*

━━━━━━━━━━━━━━━━━━

{LanguageManager.get_texto(idioma, 'mensajes', 'finalizado')}"""
        elif idioma == 'it':
            mensaje = f"""💰 **¡PREZZO OTTIMALE CALCOLATO!** 💰

━━━━━━━━━━━━━━━━━━

💵 Prezzo di acquisto: {precio_compra}€
📈 Prezzo suggerito: {precio_final}€
💰 Margine: {precio_final - precio_compra}€ ({((precio_final - precio_compra) / precio_compra * 100):.0f}%)

━━━━━━━━━━━━━━━━━━

💡 *Questo prezzo massimizza i tuoi guadagni mantenendo competitività*

━━━━━━━━━━━━━━━━━━

{LanguageManager.get_texto(idioma, 'mensajes', 'finalizado')}"""
        else:  # inglés
            mensaje = f"""💰 **OPTIMAL PRICE CALCULATED!** 💰

━━━━━━━━━━━━━━━━━━

💵 Purchase price: {precio_compra}€
📈 Suggested price: {precio_final}€
💰 Margin: {precio_final - precio_compra}€ ({((precio_final - precio_compra) / precio_compra * 100):.0f}%)

━━━━━━━━━━━━━━━━━━

💡 *This price maximizes your earnings while maintaining competitiveness*

━━━━━━━━━━━━━━━━━━

{LanguageManager.get_texto(idioma, 'mensajes', 'finalizado')}"""
        
        botones = MenuManager.get_botones_volver(idioma)
        reply_markup = InlineKeyboardMarkup(botones)
        
        await update.message.reply_text(mensaje, reply_markup=reply_markup)
        
        # Limpiar datos del usuario
        del user_data[user_id]
        
    except ValueError:
        if idioma == 'es':
            await update.message.reply_text("❌ **Error: Formato inválido** ❌\n\n━━━━━━━━━━━━━━━━━━\nPor favor, ingresa un número válido.\n💡 Ejemplos: 15, 25.50, 30€\n━━━━━━━━━━━━━━━━━━")
        elif idioma == 'it':
            await update.message.reply_text("❌ **Errore: Formato non valido** ❌\n\n━━━━━━━━━━━━━━━━━━\nPer favore, inserisci un numero valido.\n💡 Esempi: 15, 25.50, 30€\n━━━━━━━━━━━━━━━━━━")
        else:  # inglés
            await update.message.reply_text("❌ **Error: Invalid format** ❌\n\n━━━━━━━━━━━━━━━━━━\nPlease enter a valid number.\n💡 Examples: 15, 25.50, 30€\n━━━━━━━━━━━━━━━━━━")

async def handle_hashtags_conversation(update, context, user_id, texto, idioma, data):
    """Maneja la conversación para generar hashtags"""
    producto = texto.lower()
    
    # Hashtags base
    hashtags = HASHTAGS_BASE.copy()
    
    # Hashtags del producto
    producto_clean = producto.replace(' ', '')
    hashtags.append(f"#{producto_clean}")
    
    # Hashtags de marca si coincide
    for marca in HASHTAGS_MARCAS:
        if marca in producto:
            hashtags.extend(HASHTAGS_MARCAS[marca])
            break
    else:
        hashtags.extend(HASHTAGS_MARCAS['default'])
    
    # Limitar a 15 hashtags
    hashtags = hashtags[:15]
    
    if idioma == 'es':
        mensaje = f"""#️⃣ **¡HASHTAGS VIRALES GENERADOS!** #️⃣

━━━━━━━━━━━━━━━━━━

🏷️ Para: {producto.upper()}
📈 Total: {len(hashtags)} hashtags optimizados

━━━━━━━━━━━━━━━━━━

{" ".join(hashtags)}

━━━━━━━━━━━━━━━━━━

{LanguageManager.get_texto(idioma, 'mensajes', 'finalizado')}"""
    elif idioma == 'it':
        mensaje = f"""#️⃣ **¡HASHTAG VIRALI GENERATI!** #️⃣

━━━━━━━━━━━━━━━━━━

🏷️ Per: {producto.upper()}
📈 Totale: {len(hashtags)} hashtag ottimizzati

━━━━━━━━━━━━━━━━━━

{" ".join(hashtags)}

━━━━━━━━━━━━━━━━━━

{LanguageManager.get_texto(idioma, 'mensajes', 'finalizado')}"""
    else:  # inglés
        mensaje = f"""#️⃣ **VIRAL HASHTAGS GENERATED!** #️⃣

━━━━━━━━━━━━━━━━━━

🏷️ For: {producto.upper()}
📈 Total: {len(hashtags)} optimized hashtags

━━━━━━━━━━━━━━━━━━

{" ".join(hashtags)}

━━━━━━━━━━━━━━━━━━

{LanguageManager.get_texto(idioma, 'mensajes', 'finalizado')}"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    await update.message.reply_text(mensaje, reply_markup=reply_markup)
    
    # Limpiar datos del usuario
    del user_data[user_id]

# Handlers principales
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Comando /start - Menú principal"""
    idioma = LanguageManager.get_idioma(context)
    welcome_text = LanguageManager.get_texto(idioma, 'bienvenida')
    
    menu = MenuManager.get_menu_principal(idioma)
    reply_markup = InlineKeyboardMarkup(menu)
    
    # Enviar el menú principal
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancela la conversación actual"""
    idioma = LanguageManager.get_idioma(context)
    mensaje = LanguageManager.get_texto(idioma, 'mensajes', 'cancelado')
    
    # Limpiar datos del usuario si existe una conversación activa
    user_id = update.message.from_user.id
    if user_id in user_data:
        del user_data[user_id]
    
    await update.message.reply_text(mensaje)
    return ConversationHandler.END

# Callback handler principal
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Maneja todos los callbacks de botones"""
    query = update.callback_query
    
    try:
        await query.answer()
    except Exception:
        pass  # Ignorar error de timeout
    
    idioma = LanguageManager.get_idioma(context)
    
    # Volver al menú principal
    if query.data == "back_to_menu":
        welcome_text = LanguageManager.get_texto(idioma, 'bienvenida')
        menu = MenuManager.get_menu_principal(idioma)
        reply_markup = InlineKeyboardMarkup(menu)
        
        try:
            await query.edit_message_text(welcome_text, reply_markup=reply_markup)
        except Exception:
            pass
        return
    
    # Cambio de idioma
    if query.data.startswith("lang_"):
        nuevo_idioma = query.data.split("_")[1]
        if nuevo_idioma in IDIOMAS:
            LanguageManager.set_idioma(context, nuevo_idioma)
            welcome_text = LanguageManager.get_texto(nuevo_idioma, 'bienvenida')
            menu = MenuManager.get_menu_principal(nuevo_idioma)
            reply_markup = InlineKeyboardMarkup(menu)
            
            try:
                await query.edit_message_text(welcome_text, reply_markup=reply_markup)
            except Exception:
                pass
        return
    
    # Selector de idioma
    if query.data == "change_language":
        keyboard = MenuManager.get_selector_idioma()
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        try:
            await query.edit_message_text(
                LanguageManager.get_texto(idioma, 'idioma', 'titulo') + "\n" + LanguageManager.get_texto(idioma, 'idioma', 'texto'),
                reply_markup=reply_markup
            )
        except Exception:
            pass
        return
    
    # Funciones principales - mostrar submenús
    if query.data == "create_description":
        await show_submenu_descripcion(query, context)
    elif query.data == "suggest_price":
        await show_submenu_precio(query, context)
    elif query.data == "generate_hashtags":
        await show_submenu_hashtags(query, context)
    elif query.data == "view_trends":
        await show_submenu_tendencias(query, context)
    elif query.data == "quick_tip":
        await show_submenu_consejo(query, context)
    elif query.data == "motivation":
        await show_submenu_motivacion(query, context)
    
    # Submenús de descripción
    elif query.data.startswith("desc_"):
        await handle_descripcion_submenu(query, context, query.data)
    
    # Submenús de precio
    elif query.data.startswith("precio_"):
        await handle_precio_submenu(query, context, query.data)
    
    # Submenús de hashtags
    elif query.data.startswith("hashtags_"):
        await handle_hashtags_submenu(query, context, query.data)
    
    # Submenús de tendencias
    elif query.data.startswith("trends_"):
        await handle_tendencias_submenu(query, context, query.data)
    
    # Submenús de consejos
    elif query.data.startswith("consejo_"):
        await handle_consejo_submenu(query, context, query.data)
    
    # Submenús de motivación
    elif query.data.startswith("motivacion_"):
        await handle_motivacion_submenu(query, context, query.data)

# Funciones de visualización de submenús
async def show_submenu_descripcion(query, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el submenú de crear descripción"""
    idioma = LanguageManager.get_idioma(context)
    titulo = LanguageManager.get_texto(idioma, 'descripcion', 'titulo')
    
    if idioma == 'es':
        texto = """Selecciona el tipo de producto para crear una descripción profesional:

📝 **Categorías disponibles:**
• Ropa y Accesorios - Vestidos, camisetas, pantalones
• Calzado - Zapatillas, botas, sandalias  
• Bolsos y Carteras - Mostradores, bandoleras
• Ropa Interior - Lencería, pijamas
• Abrigos y Chaquetas - Abrigos, cazadoras

━━━━━━━━━━━━━━━━━━"""
    elif idioma == 'it':
        texto = """Seleziona il tipo di prodotto per creare una descrizione professionale:

📝 **Categorie disponibili:**
• Abbigliamento e Accessori - Vestiti, camicie, pantaloni
• Scarpe - Sneakers, stivali, sandali
• Borse e Portafogli - Tracolla, a spalla
• Intimo - Lingerie, pigiami
• Giacche e Cappotti - Cappotti, giacche

━━━━━━━━━━━━━━━━━━"""
    else:  # inglés
        texto = """Select product type to create a professional description:

📝 **Available categories:**
• Clothing & Accessories - Dresses, shirts, pants
• Shoes - Sneakers, boots, sandals
• Bags & Wallets - Crossbody, shoulder bags
• Underwear - Lingerie, pajamas
• Coats & Jackets - Coats, jackets

━━━━━━━━━━━━━━━━━━"""
    
    keyboard = MenuManager.get_submenu_descripcion(idioma)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(f"{titulo}\n\n{texto}", reply_markup=reply_markup)
    except Exception:
        pass

async def show_submenu_precio(query, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el submenú de sugerir precio"""
    idioma = LanguageManager.get_idioma(context)
    titulo = LanguageManager.get_texto(idioma, 'precio', 'titulo')
    
    if idioma == 'es':
        texto = """Selecciona la categoría para calcular el precio óptimo:

💰 **Análisis de mercado por categoría:**
• Ropa de Día - Casual, trabajo, estudio
• Ropa de Noche - Elegante, fiesta, eventos
• Calzado Deportivo - Running, entrenamiento
• Calzado Formal - Oficina, ceremonias
• Bolsos de Marca - Lujo, diseño exclusivo

━━━━━━━━━━━━━━━━━━"""
    elif idioma == 'it':
        texto = """Seleziona la categoria per calcolare il prezzo ottimale:

💰 **Analisi di mercato per categoria:**
• Abbigliamento da Giorno - Casual, lavoro, studio
• Abbigliamento da Sera - Elegante, festa, eventi
• Scarpe Sportive - Running, allenamento
• Scarpe Formali - Ufficio, cerimonie
• Borse di Marca - Lusso, design esclusivo

━━━━━━━━━━━━━━━━━━"""
    else:  # inglés
        texto = """Select category to calculate optimal price:

💰 **Market analysis by category:**
• Day Wear - Casual, work, study
• Night Wear - Elegant, party, events
• Sports Shoes - Running, training
• Formal Shoes - Office, ceremonies
• Brand Bags - Luxury, exclusive design

━━━━━━━━━━━━━━━━━━"""
    
    keyboard = MenuManager.get_submenu_precio(idioma)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(f"{titulo}\n\n{texto}", reply_markup=reply_markup)
    except Exception:
        pass

async def show_submenu_hashtags(query, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el submenú de generar hashtags"""
    idioma = LanguageManager.get_idioma(context)
    titulo = LanguageManager.get_texto(idioma, 'hashtags', 'titulo')
    
    if idioma == 'es':
        texto = """Selecciona la categoría para generar hashtags virales:

#️⃣ **Hashtags optimizados por nicho:**
• Ropa Mujer - Tendencias femeninas
• Ropa Hombre - Estilo masculino
• Ropa Niño - Infantil y juvenil
• Calzado - Todo tipo de calzado
• Accesorios - Complementos y joyería

━━━━━━━━━━━━━━━━━━"""
    elif idioma == 'it':
        texto = """Seleziona la categoria per generare hashtag virali:

#️⃣ **Hashtag ottimizzati per nicchia:**
• Abbigliamento Donna - Tendenze femminili
• Abbigliamento Uomo - Stile maschile
• Abbigliamento Bambino - Infantile e giovanile
• Scarpe - Tutti i tipi di calzature
• Accessori - Complementi e gioielleria

━━━━━━━━━━━━━━━━━━"""
    else:  # inglés
        texto = """Select category to generate viral hashtags:

#️⃣ **Hashtags optimized by niche:**
• Women's Clothing - Female trends
• Men's Clothing - Male style
• Kids' Clothing - Children and youth
• Shoes - All types of footwear
• Accessories - Complements and jewelry

━━━━━━━━━━━━━━━━━━"""
    
    keyboard = MenuManager.get_submenu_hashtags(idioma)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(f"{titulo}\n\n{texto}", reply_markup=reply_markup)
    except Exception:
        pass

async def show_submenu_tendencias(query, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el submenú de tendencias"""
    idioma = LanguageManager.get_idioma(context)
    titulo = LanguageManager.get_texto(idioma, 'tendencias', 'titulo')
    
    if idioma == 'es':
        texto = """Explora las tendencias actuales del mercado:

📊 **Análisis completo del mercado:**
• Marcas Trending - Las más buscadas
• Productos Populares - Lo que vende más
• Precios del Mercado - Rangos promedio
• Estilos de Temporada - Tendencias actuales
• Tips de Venta - Estrategias probadas

━━━━━━━━━━━━━━━━━━"""
    elif idioma == 'it':
        texto = """Esplora le tendenze attuali del mercato:

📊 **Analisi completa del mercato:**
• Marche Trending - Le più cercate
• Prodotti Popolari - Cosa vende di più
• Prezzi di Mercato - Range medi
• Stili di Stagione - Tendenze attuali
• Consigli Vendita - Strategie provate

━━━━━━━━━━━━━━━━━━"""
    else:  # inglés
        texto = """Explore current market trends:

📊 **Complete market analysis:**
• Trending Brands - Most searched
• Popular Products - What sells best
• Market Prices - Average ranges
• Seasonal Styles - Current trends
• Sales Tips - Proven strategies

━━━━━━━━━━━━━━━━━━"""
    
    keyboard = MenuManager.get_submenu_tendencias(idioma)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(f"{titulo}\n\n{texto}", reply_markup=reply_markup)
    except Exception:
        pass

async def show_submenu_consejo(query, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el submenú de consejos rápidos"""
    idioma = LanguageManager.get_idioma(context)
    titulo = LanguageManager.get_texto(idioma, 'consejo', 'titulo')
    
    if idioma == 'es':
        texto = """Consejos expertos para maximizar tus ventas:

💡 **Áreas de mejora profesional:**
• Tips para Fotos - Iluminación y ángulos
• Escribir Descripciones - Textos que venden
• Fijar Precios - Estrategias de precios
• Optimizar Publicaciones - SEO en Vinted
• Mejorar Valoración - Reseñas 5 estrellas

━━━━━━━━━━━━━━━━━━"""
    elif idioma == 'it':
        texto = """Consigli esperti per massimizzare le tue vendite:

💡 **Aree di miglioramento professionale:**
• Consigli Foto - Illuminazione e angoli
• Scrivere Descrizioni - Testi che vendono
• Stabilire Prezzi - Strategie di prezzo
• Ottimizzare Pubblicazioni - SEO su Vinted
• Migliorare Valutazione - Recensioni 5 stelle

━━━━━━━━━━━━━━━━━━"""
    else:  # inglés
        texto = """Expert tips to maximize your sales:

💡 **Professional improvement areas:**
• Photo Tips - Lighting and angles
• Write Descriptions - Texts that sell
• Set Prices - Pricing strategies
• Optimize Listings - SEO on Vinted
• Improve Rating - 5-star reviews

━━━━━━━━━━━━━━━━━━"""
    
    keyboard = MenuManager.get_submenu_consejo(idioma)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(f"{titulo}\n\n{texto}", reply_markup=reply_markup)
    except Exception:
        pass

async def show_submenu_motivacion(query, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el submenú de motivación"""
    idioma = LanguageManager.get_idioma(context)
    titulo = LanguageManager.get_texto(idioma, 'motivacion', 'titulo')
    
    if idioma == 'es':
        texto = """Dosis diarias de motivación para vendedores:

🔥 **Fuentes de inspiración:**
• Frases Diarias - Motivación diaria
• Mentalidad de Vendedor - Pensamiento exitoso
• Estrategias de Éxito - Técnicas probadas
• Historias de Éxito - Casos reales
• Tips de Productividad - Optimiza tu tiempo

━━━━━━━━━━━━━━━━━━"""
    elif idioma == 'it':
        texto = """Dosi giornaliere di motivazione per venditori:

🔥 **Fonti di ispirazione:**
• Frasi Giornaliere - Motivazione quotidiana
• Mentalità Venditore - Pensiero di successo
• Strategie Successo - Tecniche provate
• Storie Successo - Casi reali
• Consigli Produttività - Ottimizza il tuo tempo

━━━━━━━━━━━━━━━━━━"""
    else:  # inglés
        texto = """Daily motivation doses for sellers:

🔥 **Inspiration sources:**
• Daily Quotes - Daily motivation
• Seller Mindset - Success thinking
• Success Strategies - Proven techniques
• Success Stories - Real cases
• Productivity Tips - Optimize your time

━━━━━━━━━━━━━━━━━━"""
    
    keyboard = MenuManager.get_submenu_motivacion(idioma)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(f"{titulo}\n\n{texto}", reply_markup=reply_markup)
    except Exception:
        pass

# Handlers de submenús
async def handle_descripcion_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de descripción"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    # Iniciar conversación para crear descripción
    user_id = query.from_user.id
    user_data[user_id] = {
        'function': 'crear_descripcion',
        'step': 1,
        'categoria': categoria
    }
    
    if categoria == "ropa":
        if idioma == 'es':
            pregunta = "� **CREAR DESCRIPCIÓN - ROPA Y ACCESORIOS**\n\n❓ *¿Qué tipo de producto vas a vender?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: Vestido, Camiseta, Pantalón, Falda, Blusa, etc."
        elif idioma == 'it':
            pregunta = "📝 **CREARE DESCRIZIONE - ABBIGLIAMENTO E ACCESSORI**\n\n❓ *Che tipo di prodotto vuoi vendere?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Vestito, Camicia, Pantaloni, Gonna, Blusa, ecc."
        else:  # inglés
            pregunta = "📝 **CREATE DESCRIPTION - CLOTHING & ACCESSORIES**\n\n❓ *What type of product are you selling?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Dress, Shirt, Pants, Skirt, Blouse, etc."
    elif categoria == "calzado":
        if idioma == 'es':
            pregunta = "👟 **CREAR DESCRIPCIÓN - CALZADO**\n\n❓ *¿Qué tipo de calzado vas a vender?*\n━━━━━━━━━━━━━━━━━━\n� Ejemplos: Zapatillas, Botas, Sandalias, Tacones, etc."
        elif idioma == 'it':
            pregunta = "👟 **CREARE DESCRIZIONE - SCARPE**\n\n❓ *Che tipo di scarpe vuoi vendere?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Sneakers, Stivali, Sandali, Tacchi, ecc."
        else:  # inglés
            pregunta = "👟 **CREATE DESCRIPTION - SHOES**\n\n❓ *What type of shoes are you selling?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Sneakers, Boots, Sandals, Heels, etc."
    elif categoria == "bolsos":
        if idioma == 'es':
            pregunta = "👜 **CREAR DESCRIPCIÓN - BOLSOS Y CARTERAS**\n\n❓ *¿Qué tipo de bolso o cartera vas a vender?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: Bolso de mano, Mochila, Cartera, Bandolera, etc."
        elif idioma == 'it':
            pregunta = "👜 **CREARE DESCRIZIONE - BORSE E PORTAFOGLI**\n\n❓ *Che tipo di borsa o portafoglio vuoi vendere?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Borsa a mano, Zaino, Portafoglio, Tracolla, ecc."
        else:  # inglés
            pregunta = "👜 **CREATE DESCRIPTION - BAGS & WALLETS**\n\n❓ *What type of bag or wallet are you selling?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Handbag, Backpack, Wallet, Crossbody, etc."
    elif categoria == "interior":
        if idioma == 'es':
            pregunta = "👕 **CREAR DESCRIPCIÓN - ROPA INTERIOR**\n\n❓ *¿Qué tipo de ropa interior vas a vender?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: Lencería, Pijamas, Conjuntos, Medias, etc."
        elif idioma == 'it':
            pregunta = "👕 **CREARE DESCRIZIONE - INTIMO**\n\n❓ *Che tipo di intimo vuoi vendere?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Lingerie, Pigiami, Completi, Calze, ecc."
        else:  # inglés
            pregunta = "👕 **CREATE DESCRIPTION - UNDERWEAR**\n\n❓ *What type of underwear are you selling?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Lingerie, Pajamas, Sets, Stockings, etc."
    elif categoria == "abrigos":
        if idioma == 'es':
            pregunta = "🧥 **CREAR DESCRIPCIÓN - ABRIGOS Y CHAQUETAS**\n\n❓ *¿Qué tipo de abrigo o chaqueta vas a vender?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: Abrigo, Cazadora, Chaqueta, Saco, etc."
        elif idioma == 'it':
            pregunta = "🧥 **CREARE DESCRIZIONE - GIACCHE E CAPPOTTI**\n\n❓ *Che tipo di giacca o cappotto vuoi vendere?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Cappotto, Giubbotto, Giacca, Sacco, ecc."
        else:  # inglés
            pregunta = "🧥 **CREATE DESCRIPTION - COATS & JACKETS**\n\n❓ *What type of coat or jacket are you selling?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Coat, Jacket, Blazer, Cardigan, etc."
    else:
        # Para otras categorías, usar plantilla directa
        await show_plantilla_directa(query, context, categoria)
        return
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(pregunta, reply_markup=reply_markup)
    except Exception:
        pass

async def show_plantilla_directa(query, context: ContextTypes.DEFAULT_TYPE, categoria: str):
    """Muestra plantilla directa para categorías no conversacionales"""
    idioma = LanguageManager.get_idioma(context)
    
    if idioma == 'es':
        texto = f"""� **DESCRIPCIÓN PARA {categoria.upper().replace('_', ' ').title()}**

✨ **Plantilla profesional:**

🏷️ **Marca:** [Nombre de la marca]
📏 **Talla/Medida:** [Especificar]
🎨 **Color:** [Color principal]
🌟 **Estado:** [Nuevo/Como nuevo/Buen estado]

📝 **Descripción:**
Increíble [producto] perfecto para [ocasión]. Diseño exclusivo que combina estilo y calidad.

💎 **Características:**
• Material de alta calidad
• Diseño atemporal
• Versatilidad para combinar
• Perfecto para [temporada]

📦 **Detalles adicionales:**
• Sin defectos visibles
• Cuidado según instrucciones
• Proviene de ambiente libre de humo

🚀 **Ideal para:** [tipo de persona/ocasión]

💰 **Precio negociable para ventas serias**

#vinted #[marca] #[categoria] #moda #segundamano"""
    elif idioma == 'it':
        texto = f"""� **DESCRIZIONE PER {categoria.upper().replace('_', ' ').title()}**

✨ **Template professionale:**

🏷️ **Marca:** [Nome marca]
📏 **Taglia/Misura:** [Specificare]
🎨 **Colore:** [Colore principale]
🌟 **Stato:** [Nuovo/Come nuovo/Buono stato]

📝 **Descrizione:**
Incredibile [prodotto] perfetto per [occasione]. Design esclusivo che combina stile e qualità.

💎 **Caratteristiche:**
• Materiale di alta qualità
• Design senza tempo
• Versatilità per abbinare
• Perfetto per [stagione]

📦 **Dettagli aggiuntivi:**
• Nessun difetto visibile
• Cura secondo istruzioni
• Proviene da ambiente senza umidità

🚀 **Ideale per:** [tipo persona/occasione]

💰 **Prezzo negoziabile per vendite serie

#vinted #[marca] #[categoria] #moda #secondamano"""
    else:  # inglés
        texto = f"""� **DESCRIPTION FOR {categoria.upper().replace('_', ' ').title()}**

✨ **Professional template:**

🏷️ **Brand:** [Brand name]
📏 **Size/Measurement:** [Specify]
🎨 **Color:** [Main color]
🌟 **Condition:** [New/Like new/Good condition]

📝 **Description:**
Incredible [product] perfect for [occasion]. Exclusive design that combines style and quality.

💎 **Features:**
• High quality material
• Timeless design
• Versatility to combine
• Perfect for [season]

📦 **Additional details:**
• No visible defects
• Care according to instructions
• Comes from smoke-free environment

🚀 **Ideal for:** [person type/occasion]

💰 **Price negotiable for serious sales

#vinted #[brand] #[category] #fashion #secondhand"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

async def handle_precio_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de precio"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    # Iniciar conversación para sugerir precio
    user_id = query.from_user.id
    user_data[user_id] = {
        'function': 'sugerir_precio',
        'step': 1,
        'categoria': categoria
    }
    
    if idioma == 'es':
        pregunta = f"💰 **SUGERIR PRECIO - {categoria.upper().replace('_', ' ')}**\n\n❓ *¿Cuánto pagaste por este producto?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: 15, 25.50, 30€\n💡 Ingresa solo el número para calcular el precio óptimo de venta"
    elif idioma == 'it':
        pregunta = f"� **SUGGERIRE PREZZO - {categoria.upper().replace('_', ' ')}**\n\n❓ *Quanto hai pagato per questo prodotto?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: 15, 25.50, 30€\n💡 Inserisci solo il numero per calcolare il prezzo ottimale di vendita"
    else:  # inglés
        pregunta = f"� **SUGGEST PRICE - {categoria.upper().replace('_', ' ')}**\n\n❓ *How much did you pay for this product?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: 15, 25.50, 30€\n💡 Enter just the number to calculate the optimal selling price"
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(pregunta, reply_markup=reply_markup)
    except Exception:
        pass

# Handlers de submenús
async def handle_descripcion_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):**
• Original box
• Sole condition
• Model rarity
• Recognized brand

📈 **Recommendation:**
Sports shoes maintain good value if in good condition."""
    elif categoria == "calzado_formal":
        if idioma == 'es':
            texto = """💰 **PRECIO ÓPTIMO - CALZADO FORMAL**

📊 **Análisis de mercado:**
• Rango de precios: 25€ - 150€
• Precio promedio: 60€
• Margen recomendado: 50-70%

💡 **Estrategia de precios:**
• Zapatos básicos: 25€ - 50€
• Marcas medianas: 50€ - 90€
• Calzado premium: 90€ - 150€

🎯 **Factores que aumentan valor:**
• Cuero genuino
• Diseño clásico
• Estado impecable
• Marca prestigiosa

📈 **Recomendación:**
Calzado formal tiene mayor margen de revalorización."""
        elif idioma == 'it':
            texto = """💰 **PREZZO OTTIMALE - SCARPE FORMALI**

📊 **Analisi di mercato:**
• Range prezzi: 25€ - 150€
• Prezzo medio: 60€
• Margine raccomandato: 50-70%

💡 **Strategia prezzi:**
• Scarpe base: 25€ - 50€
• Marche medie: 50€ - 90€
• Scarpe premium: 90€ - 150€

🎯 **Fattori che aumentano valore:**
• Pelle genuina
• Design classico
• Stato impeccabile
• Marca prestigiosa

📈 **Raccomandazione:**
Le scarpe formali hanno maggior margine di rivalutazione."""
        else:  # inglés
            texto = """💰 **OPTIMAL PRICE - FORMAL SHOES**

📊 **Market analysis:**
• Price range: 25€ - 150€
• Average price: 60€
• Recommended margin: 50-70%

💡 **Pricing strategy:**
• Basic shoes: 25€ - 50€
• Mid-range brands: 50€ - 90€
• Premium shoes: 90€ - 150€

🎯 **Value-increasing factors:**
• Genuine leather
• Classic design
• Impeccable condition
• Prestigious brand

📈 **Recommendation:**
Formal shoes have higher revaluation margin."""
    elif categoria == "bolsos_marca":
        if idioma == 'es':
            texto = """💰 **PRECIO ÓPTIMO - BOLSOS DE MARCA**

📊 **Análisis de mercado:**
• Rango de precios: 30€ - 300€
• Precio promedio: 80€
• Margen recomendado: 40-60%

💡 **Estrategia de precios:**
• Bolsos pequeños: 30€ - 60€
• Bolsos medianos: 60€ - 120€
• Bolsos grandes: 120€ - 300€

🎯 **Factores que aumentan valor:**
• Autenticidad verificable
• Dust bag y certificado
• Estado del cuero
• Rareza del modelo

📈 **Recomendación:**
Bolsos de marca son inversión segura si son auténticos."""
        elif idioma == 'it':
            texto = """💰 **PREZZO OTTIMALE - BORSE DI MARCA**

📊 **Analisi di mercato:**
• Range prezzi: 30€ - 300€
• Prezzo medio: 80€
• Margine raccomandato: 40-60%

💡 **Strategia prezzi:**
• Borse piccole: 30€ - 60€
• Borse medie: 60€ - 120€
• Borse grandi: 120€ - 300€

🎯 **Fattori che aumentano valore:**
• Autenticità verificabile
• Dust bag e certificato
• Stato pelle
• Rarità modello

📈 **Raccomandazione:**
Le borse di marca sono investimento sicuro se autentiche."""
        else:  # inglés
            texto = """💰 **OPTIMAL PRICE - BRAND BAGS**

📊 **Market analysis:**
• Price range: 30€ - 300€
• Average price: 80€
• Recommended margin: 40-60%

💡 **Pricing strategy:**
• Small bags: 30€ - 60€
• Medium bags: 60€ - 120€
• Large bags: 120€ - 300€

🎯 **Value-increasing factors:**
• Verifiable authenticity
• Dust bag and certificate
• Leather condition
• Model rarity

📈 **Recommendation:**
Brand bags are safe investment if authentic."""
    else:
        # Mensaje genérico para categorías no implementadas
        if idioma == 'es':
            texto = f"""💰 **ANÁLISIS DE PRECIOS - {categoria.upper().replace('_', ' ').title()}**

📊 **Análisis en desarrollo:**

Esta categoría está siendo analizada. Pronto tendrás información detallada de precios para {categoria.replace('_', ' ')}.

💡 **Mientras tanto, consulta las categorías principales disponibles.**

🚀 **Vuelve pronto para análisis especializados.**

━━━━━━━━━━━━━━━━━━"""
        elif idioma == 'it':
            texto = f"""💰 **ANALISI PREZZI - {categoria.upper().replace('_', ' ').title()}**

📊 **Analisi in sviluppo:**

Questa categoria è in fase di analisi. Presto avrai informazioni dettagliate sui prezzi per {categoria.replace('_', ' ')}.

💡 **Nel frattempo, consulta le categorie principali disponibili.**

🚀 **Torna presto per analisi specializzate.**

━━━━━━━━━━━━━━━━━━"""
        else:  # inglés
            texto = f"""💰 **PRICE ANALYSIS - {categoria.upper().replace('_', ' ').title()}**

📊 **Analysis in development:**

This category is being analyzed. Soon you'll have detailed price information for {categoria.replace('_', ' ')}.

💡 **Meanwhile, check the main available categories.**

🚀 **Come back soon for specialized analysis.**

━━━━━━━━━━━━━━━━━━"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

async def handle_hashtags_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de hashtags"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    if categoria == "mujer":
        hashtags = [
            "#vinted", "#segundamano", "#moda", "#outfit",
            "#ropamujer", "#vestidos", "#camisetas", "#pantalones",
            "#faldas", "#blusas", "#modafemenina", "#estilofemenino",
            "#tendencias", "#look", "#fashion", "#style"
        ]
        
        if idioma == 'es':
            texto = f"""#️⃣ **HASHTAGS PARA ROPA MUJER**

📈 **15 hashtags optimizados:**
{" ".join(hashtags)}

💡 **Consejos de uso:**
• Usa hashtags específicos de la prenda
• Incluye marca si es reconocida
• Añade hashtags de temporada
• Combina hashtags generales y específicos

🎯 **Resultados esperados:**
• +40% más visibilidad
• Mayor alcance orgánico
• Público objetivo cualificado"""
        elif idioma == 'it':
            texto = f"""#️⃣ **HASHTAG PER ABBIGLIAMENTO DONNA**

📈 **15 hashtag ottimizzati:**
{" ".join(hashtags)}

💡 **Consigli d'uso:**
• Usa hashtag specifici del capo
• Includi marca se riconosciuta
• Aggiungi hashtag di stagione
• Combina hashtag generici e specifici

🎯 **Risultati attesi:**
• +40% più visibilità
• Maggiore reach organico
• Pubblico target qualificato"""
        else:  # inglés
            texto = f"""#️⃣ **HASHTAGS FOR WOMEN'S CLOTHING**

📈 **15 optimized hashtags:**
{" ".join(hashtags)}

💡 **Usage tips:**
• Use item-specific hashtags
• Include brand if recognized
• Add seasonal hashtags
• Combine general and specific hashtags

🎯 **Expected results:**
• +40% more visibility
• Greater organic reach
• Qualified target audience"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

async def handle_tendencias_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de tendencias"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    if categoria == "marcas":
        marcas_aleatorias = random.sample(MARCAS_TENDENCIA, 5)
        
        if idioma == 'es':
            texto = f"""📊 **MARCAS TRENDING ACTUALES**

🔥 **Top 5 marcas más buscadas:**
{chr(10).join([f"🏆 {i+1}. {marca}" for i, marca in enumerate(marcas_aleatorias)])}

📈 **Insights del mercado:**
• Zara lidera búsquedas (+25%)
• Mango en segundo lugar (+18%)
• H&M mantiene crecimiento (+12%)
• Bershka en alza (+15%)
• Stradivarius tendencia emergente (+20%)

💡 **Oportunidad:**
Productos de estas marcas venden 40% más rápido"""
        elif idioma == 'it':
            texto = f"""📊 **MARCHE TRENDING ATTUALI**

🔥 **Top 5 marche più cercate:**
{chr(10).join([f"🏆 {i+1}. {marca}" for i, marca in enumerate(marcas_aleatorias)])}

📈 **Insights del mercato:**
• Zara leader ricerche (+25%)
• Mango secondo posto (+18%)
• H&M mantiene crescita (+12%)
• Bershka in aumento (+15%)
• Stradivarius tendenza emergente (+20%)

💡 **Opportunità:**
Prodotti di queste marche vendono 40% più velocemente"""
        else:  # inglés
            texto = f"""📊 **CURRENT TRENDING BRANDS**

🔥 **Top 5 most searched brands:**
{chr(10).join([f"🏆 {i+1}. {marca}" for i, marca in enumerate(marcas_aleatorias)])}

📈 **Market insights:**
• Zara leads searches (+25%)
• Mango second place (+18%)
• H&M maintains growth (+12%)
• Bershka on the rise (+15%)
• Stradivarius emerging trend (+20%)

💡 **Opportunity:**
Products from these brands sell 40% faster"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

async def handle_consejo_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de consejos"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    if categoria == "fotos":
        if idioma == 'es':
            texto = """📸 **TIPS PROFESIONALES PARA FOTOS**

💡 **Iluminación perfecta:**
• Luz natural cerca de ventana
• Evitar sombras duras
• Mejor hora: 10am-4pm
• No usar flash directo

📱 **Ángulos recomendados:**
• Frontal: Muestra prenda completa
• Detalles: Texturas y costuras
• Trasero: Cierres y etiquetas
• Lateral: Caída y silueta

🎨 **Fondo y composición:**
• Fondo neutro o blanco
• Superficie limpia y plana
• Espacio suficiente alrededor
• Sin objetos distractores

⭐ **Errores comunes a evitar:**
• Fotos borrosas
• Luz artificial amarilla
• Perspectiva distorsionada
• Demasiados filtros

📈 **Resultado: Fotos profesionales que venden 50% más rápido**"""
        elif idioma == 'it':
            texto = """📸 **CONSIGLI PROFESSIONALI PER FOTO**

💡 **Illuminazione perfetta:**
• Luce naturale vicino finestra
• Evitare ombre dure
• Miglior ora: 10am-4pm
• Non usare flash diretto

📱 **Angoli raccomandati:**
• Frontale: Mostra capo completo
• Dettagli: Texture e cuciture
• Dietro: Chiusure ed etichette
• Laterale: Cadenza e silhouette

🎨 **Sfondo e composizione:**
• Sfondo neutro o bianco
• Superficie pulita e piana
• Spazio sufficiente intorno
• Senza oggetti distrattori

⭐ **Errori comuni da evitare:**
• Foto sfocate
• Luce artificiale gialla
• Prospettiva distorta
• Troppi filtri

📈 **Risultato: Foto professionali che vendono 50% più velocemente**"""
        else:  # inglés
            texto = """📸 **PROFESSIONAL PHOTO TIPS**

💡 **Perfect lighting:**
• Natural light near window
• Avoid harsh shadows
• Best time: 10am-4pm
• Don't use direct flash

📱 **Recommended angles:**
• Front: Shows complete garment
• Details: Textures and seams
• Back: Closures and tags
• Side: Drape and silhouette

🎨 **Background and composition:**
• Neutral or white background
• Clean, flat surface
• Enough space around
• No distracting objects

⭐ **Common mistakes to avoid:**
• Blurry photos
• Yellow artificial light
• Distorted perspective
• Too many filters

📈 **Result: Professional photos that sell 50% faster**"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

async def handle_motivacion_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de motivación"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    if categoria == "frases":
        frase = random.choice(FRASES_MOTIVACION)
        
        if idioma == 'es':
            texto = f"""🎯 **FRASE DE MOTIVACIÓN DIARIA**

💪 **Mensaje del día:**
{frase}

🌟 **Reflexión:**
Cada publicación es una nueva oportunidad. La constancia construye éxito.

📈 **Acción recomendada:**
Aplica esta mentalidad en tu próxima venta y observa los resultados.

🔥 **Recuerda:**
Los grandes vendedores no nacen, se construyen día a día con perseverancia.

💎 **Mantra del día:**
"Hoy vendo con pasión y profesionalismo"

🚀 **A por esa venta!**"""
        elif idioma == 'it':
            texto = f"""🎯 **FRASE DI MOTIVAZIONE GIORNALIERA**

💪 **Messaggio del giorno:**
{frase}

🌟 **Riflessione:**
Ogni pubblicazione è una nuova opportunità. La costanza costruisce successo.

📈 **Azione raccomandata:**
Applica questa mentalità nella tua prossima vendita e osserva i risultati.

🔥 **Ricorda:**
I grandi venditori non nascono, si costruiscono giorno per giorno con perseveranza.

💎 **Mantra del giorno:**
"Oggi vendo con passione e professionalità"

🚀 **A quella vendita!**"""
        else:  # inglés
            texto = f"""🎯 **DAILY MOTIVATION QUOTE**

💪 **Today's message:**
{frase}

🌟 **Reflection:**
Every listing is a new opportunity. Consistency builds success.

📈 **Recommended action:**
Apply this mindset to your next sale and watch the results.

🔥 **Remember:**
Great sellers aren't born, they're built day by day with perseverance.

💎 **Today's mantra:**
"Today I sell with passion and professionalism"

🚀 **Go for that sale!**"""
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

# Configuración principal
def main():
    """Función principal del bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logger.error("No se encontró el token del bot. Configura TELEGRAM_BOT_TOKEN en tu archivo .env")
        return
    
    application = Application.builder().token(token).build()
    
    # Registrar handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("cancel", cancel))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Handler para mensajes de texto en conversaciones
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    logger.info("Bot iniciado correctamente")
    application.run_polling()

if __name__ == '__main__':
    main()
