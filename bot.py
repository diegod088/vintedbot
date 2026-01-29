#!/usr/bin/env python3
"""
Bot de Telegram para Vendedores - Asistente de Negocio Profesional
Desarrollado para optimizar ventas en Vinted y plataformas similares
"""

import logging
import os
import random
import openai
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
            'error': '❌ Error en el proceso',
            'finalizado': '🎯 ¡Proceso finalizado con éxito!'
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
            'error': '❌ Errore nel processo',
            'finalizado': '🎯 Processo finalizzato con successo!'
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
            'error': '❌ Process error',
            'finalizado': '🎯 Process completed successfully!'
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
        if idioma == 'es':
            return [
                [
                    InlineKeyboardButton("📝 Crear Descripción", callback_data="create_description"),
                    InlineKeyboardButton("💰 Sugerir Precio", callback_data="suggest_price")
                ],
                [
                    InlineKeyboardButton("#️⃣ Generar Hashtags", callback_data="generate_hashtags"),
                    InlineKeyboardButton("📊 Ver Tendencias", callback_data="view_trends")
                ],
                [
                    InlineKeyboardButton("💡 Consejo Rápido", callback_data="quick_tip"),
                    InlineKeyboardButton("🔥 Motivación", callback_data="motivation")
                ],
                [
                    InlineKeyboardButton("🌍 Cambiar Idioma", callback_data="change_language")
                ],
                [
                    InlineKeyboardButton("⬅️ Volver", callback_data="back_to_menu")
                ]
            ]
        elif idioma == 'it':
            return [
                [
                    InlineKeyboardButton("📝 Crea Descrizione", callback_data="create_description"),
                    InlineKeyboardButton("💰 Suggerisci Prezzo", callback_data="suggest_price")
                ],
                [
                    InlineKeyboardButton("#️⃣ Genera Hashtag", callback_data="generate_hashtags"),
                    InlineKeyboardButton("📊 Vedi Tendenze", callback_data="view_trends")
                ],
                [
                    InlineKeyboardButton("💡 Consiglio Veloce", callback_data="quick_tip"),
                    InlineKeyboardButton("🔥 Motivazione", callback_data="motivation")
                ],
                [
                    InlineKeyboardButton("🌍 Cambia Lingua", callback_data="change_language")
                ],
                [
                    InlineKeyboardButton("⬅️ Torna Indietro", callback_data="back_to_menu")
                ]
            ]
        else:  # inglés
            return [
                [
                    InlineKeyboardButton("📝 Create Description", callback_data="create_description"),
                    InlineKeyboardButton("💰 Suggest Price", callback_data="suggest_price")
                ],
                [
                    InlineKeyboardButton("#️⃣ Generate Hashtags", callback_data="generate_hashtags"),
                    InlineKeyboardButton("📊 View Trends", callback_data="view_trends")
                ],
                [
                    InlineKeyboardButton("💡 Quick Tip", callback_data="quick_tip"),
                    InlineKeyboardButton("🔥 Motivation", callback_data="motivation")
                ],
                [
                    InlineKeyboardButton("🌍 Change Language", callback_data="change_language")
                ],
                [
                    InlineKeyboardButton("⬅️ Go Back", callback_data="back_to_menu")
                ]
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
        # Guardar estado y generar descripción con IA
        user_data[user_id]['estado'] = texto
        
        # Obtener datos del usuario
        producto = user_data[user_id]['producto']
        marca = user_data[user_id]['marca']
        talla = user_data[user_id]['talla']
        estado = user_data[user_id]['estado']
        categoria = user_data[user_id]['categoria']
        
        try:
            # Configurar OpenAI
            openai.api_key = os.getenv("OPENAI_API_KEY")
            
            # Crear prompt para generar descripción
            if idioma == 'es':
                prompt = f"""Genera una descripción profesional y atractiva para Vinted con los siguientes datos:

Producto: {producto}
Marca: {marca}
Talla: {talla}
Estado: {estado}
Categoría: {categoria}

Instrucciones:
- Usa emojis y formato markdown para hacerla visualmente atractiva
- Incluye secciones claras: marca, talla, estado, descripción, características, detalles adicionales
- Sé específico y usa palabras clave que los compradores buscarían
- Menciona la versatilidad del producto
- Incluye hashtags relevantes para Vinted
- El tono debe ser profesional pero amigable
- Destaca los puntos fuertes del producto
- Incluye llamada a la acción para copiar y pegar

Formato de ejemplo:
✨ **¡DESCRIPCIÓN PROFESIONAL GENERADA!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Marca:** [marca]
📏 **Talla:** [talla]
🎨 **Color:** [sugerir color basado en el producto]
🌟 **Estado:** [estado]

📝 **Descripción:**
[descripción detallada y atractiva]

💎 **Características:**
• [característica 1]
• [característica 2]
• [característica 3]
• [característica 4]

📦 **Detalles adicionales:**
• [detalle 1]
• [detalle 2]
• [detalle 3]
• [detalle 4]

🚀 **Ideal para:** [usos sugeridos]

💰 **Precio negociable para ventas serias**

#vinted #[marca] #[producto] #[categoria] #moda #secondamano

━━━━━━━━━━━━━━━━━━

🎯 *Copia y pega esta descripción en tu publicación Vinted*"""
            
            elif idioma == 'it':
                prompt = f"""Genera una descrizione professionale e attraente per Vinted con i seguenti dati:

Prodotto: {producto}
Marca: {marca}
Taglia: {talla}
Stato: {estado}
Categoria: {categoria}

Istruzioni:
- Usa emoji e formato markdown per renderla visivamente attraente
- Includi sezioni chiare: marca, taglia, stato, descrizione, caratteristiche, dettagli aggiuntivi
- Sii specifico e usa parole chiave che gli acquirenti cercano
- Menziona la versatilità del prodotto
- Includi hashtag rilevanti per Vinted
- Il tono deve essere professionale ma amichevole
- Evidenzia i punti di forza del prodotto
- Includi call to action per copiare e incollare

Formato esempio:
✨ **¡DESCRIZIONE PROFESSIONALE GENERATA!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Marca:** [marca]
📏 **Taglia:** [taglia]
🎨 **Colore:** [suggerire colore basato sul prodotto]
🌟 **Stato:** [stato]

📝 **Descrizione:**
[descrizione dettagliata e attraente]

💎 **Caratteristiche:**
• [caratteristica 1]
• [caratteristica 2]
• [caratteristica 3]
• [caratteristica 4]

📦 **Dettagli aggiuntivi:**
• [dettaglio 1]
• [dettaglio 2]
• [dettaglio 3]
• [dettaglio 4]

🚀 **Ideale per:** [usi suggeriti]

💰 **Prezzo negoziabile per vendite serie**

#vinted #[marca] #[prodotto] #[categoria] #moda #secondamano

━━━━━━━━━━━━━━━━━━

🎯 *Copia e incolla questa descrizione nella tua pubblicazione Vinted*"""
            
            else:  # inglés
                prompt = f"""Generate a professional and attractive description for Vinted with the following data:

Product: {producto}
Brand: {marca}
Size: {talla}
Condition: {estado}
Category: {categoria}

Instructions:
- Use emojis and markdown formatting to make it visually attractive
- Include clear sections: brand, size, condition, description, features, additional details
- Be specific and use keywords that buyers search for
- Mention the versatility of the product
- Include relevant hashtags for Vinted
- The tone should be professional but friendly
- Highlight the product's strengths
- Include call to action to copy and paste

Example format:
✨ **PROFESSIONAL DESCRIPTION GENERATED!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Brand:** [brand]
📏 **Size:** [size]
🎨 **Color:** [suggest color based on product]
🌟 **Condition:** [condition]

📝 **Description:**
[detailed and attractive description]

💎 **Features:**
• [feature 1]
• [feature 2]
• [feature 3]
• [feature 4]

📦 **Additional details:**
• [detail 1]
• [detail 2]
• [detail 3]
• [detail 4]

🚀 **Ideal for:** [suggested uses]

💰 **Price negotiable for serious sales**

#vinted #[brand] #[product] #[category] #fashion #secondhand

━━━━━━━━━━━━━━━━━━

🎯 *Copy and paste this description in your Vinted listing*"""
            
            # Llamada a la API de OpenAI (v1.0+)
            client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Eres un experto en crear descripciones atractivas para Vinted que generan ventas rápidas."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            descripcion = response.choices[0].message.content.strip()
            
        except Exception as e:
            # Si hay error con OpenAI, usar descripción de respaldo
            logging.error(f"Error generando descripción con IA: {e}")
            
            if idioma == 'es':
                descripcion = f"""✨ **¡DESCRIPCIÓN PROFESIONAL GENERADA!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Marca:** {marca}
📏 **Talla:** {talla}
🎨 **Color:** [sugerir color basado en el producto]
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

#vinted #{marca.lower()} #{producto.lower().replace(' ', '')} #{categoria} #moda #secondamano

━━━━━━━━━━━━━━━━━━

🎯 *Copia y pega esta descripción en tu publicación Vinted*"""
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
• Perfetto per combinare con molteplici look
• Ideale per la stagione attuale

📦 **Dettagli aggiuntivi:**
• Nessun difetto visibile
• Cura secondo istruzioni del produttore
• Proviene da ambiente senza umidità
• {estado}

🚀 **Ideale per:** Uso quotidiano, lavoro, eventi speciali

💰 **Prezzo negoziabile per vendite serie**

#vinted #{marca.lower()} #{producto.lower().replace(' ', '')} #{categoria} #moda #secondamano

━━━━━━━━━━━━━━━━━━

🎯 *Copia e incolla questa descrizione nella tua pubblicazione Vinted*"""
            else:  # inglés
                descripcion = f"""✨ **PROFESSIONAL DESCRIPTION GENERATED!** ✨

━━━━━━━━━━━━━━━━━━

🏷️ **Brand:** {marca}
📏 **Size:** {talla}
🎨 **Color:** [suggest color based on product]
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

#vinted #{marca.lower()} #{producto.lower().replace(' ', '')} #{categoria} #fashion #secondhand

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
        pregunta = f"💰 **SUGGERIRE PREZZO - {categoria.upper().replace('_', ' ')}**\n\n❓ *Quanto hai pagato per questo prodotto?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: 15, 25.50, 30€\n💡 Inserisci solo il numero per calcolare il prezzo ottimale di vendita"
    else:  # inglés
        pregunta = f"💰 **SUGGEST PRICE - {categoria.upper().replace('_', ' ')}**\n\n❓ *How much did you pay for this product?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: 15, 25.50, 30€\n💡 Enter just the number to calculate the optimal selling price"
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(pregunta, reply_markup=reply_markup)
    except Exception:
        pass
async def handle_hashtags_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de hashtags"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    # Iniciar conversación para generar hashtags
    user_id = query.from_user.id
    user_data[user_id] = {
        'function': 'generar_hashtags',
        'step': 1,
        'categoria': categoria
    }
    
    if idioma == 'es':
        pregunta = f"#️⃣ **GENERAR HASHTAGS - {categoria.upper().replace('_', ' ')}**\n\n❓ *¿Qué producto vas a vender?*\n━━━━━━━━━━━━━━━━━━\n💡 Ejemplos: Vestido, Camiseta, Zapatillas, Bolso\n💡 Ingresa el nombre del producto para generar hashtags virales"
    elif idioma == 'it':
        pregunta = f"#️⃣ **GENERARE HASHTAG - {categoria.upper().replace('_', ' ')}**\n\n❓ *Che prodotto vuoi vendere?*\n━━━━━━━━━━━━━━━━━━\n💡 Esempi: Vestito, Camicia, Sneakers, Borsa\n💡 Inserisci il nome del prodotto per generare hashtag virali"
    else:  # inglés
        pregunta = f"#️⃣ **GENERATE HASHTAGS - {categoria.upper().replace('_', ' ')}**\n\n❓ *What product are you selling?*\n━━━━━━━━━━━━━━━━━━\n💡 Examples: Dress, Shirt, Sneakers, Bag\n💡 Enter the product name to generate viral hashtags"
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(pregunta, reply_markup=reply_markup)
    except Exception:
        pass

async def handle_tendencias_submenu(query, context: ContextTypes.DEFAULT_TYPE, data: str):
    """Maneja las opciones del submenú de tendencias"""
    idioma = LanguageManager.get_idioma(context)
    categoria = data.split("_")[1]
    
    if categoria == "marcas":
        if idioma == 'es':
            texto = """📊 **MARCAS TRENDING - ENERO 2026**

🔥 **Top 5 Marcas Más Buscadas:**
1. **Zara** - +45% búsquedas este mes
2. **Mango** - +32% búsquedas este mes  
3. **H&M** - +28% búsquedas este mes
4. **Bershka** - +25% búsquedas este mes
5. **Stradivarius** - +22% búsquedas este mes

💡 **Insights de Mercado:**
- Las marcas españolas dominan el 60% del mercado
- Zara lidera en vestidos y blusas
- Mango destaca en pantalones y abrigos
- H&M es fuerte en básicos asequibles

📈 **Tendencia Creciente:**
Sostenibilidad y ropa reciclada (+180% interés)

🎯 **Recomendación:**
Enfócate en estas marcas para mayor visibilidad."""
        elif idioma == 'it':
            texto = """📊 **MARCHE TRENDING - GENNAIO 2026**

🔥 **Top 5 Marche Più Cercate:**
1. **Zara** - +45% ricerche questo mese
2. **Mango** - +32% ricerche questo mese
3. **H&M** - +28% ricerche questo mese
4. **Bershka** - +25% ricerche questo mese
5. **Stradivarius** - +22% ricerche questo mese

� **Insights di Mercato:**
- I marchi spagnoli dominano il 60% del mercato
- Zara leader in vestiti e camicie
- Mango eccelle in pantaloni e cappotti
- H&M forte in basic accessibili

📈 **Trend in Crescita:**
Sostenibilità e abbigliamento riciclato (+180% interesse)

🎯 **Raccomandazione:**
Concentrati su questi marchi per maggiore visibilità."""
        else:  # inglés
            texto = """📊 **TRENDING BRANDS - JANUARY 2026**

🔥 **Top 5 Most Searched Brands:**
1. **Zara** - +45% searches this month
2. **Mango** - +32% searches this month
3. **H&M** - +28% searches this month
4. **Bershka** - +25% searches this month
5. **Stradivarius** - +22% searches this month

💡 **Market Insights:**
- Spanish brands dominate 60% of market
- Zara leads in dresses and blouses
- Mango excels in pants and coats
- H&M strong in affordable basics

📈 **Growing Trend:**
Sustainability and recycled clothing (+180% interest)

🎯 **Recommendation:**
Focus on these brands for better visibility."""
    
    elif categoria == "productos":
        if idioma == 'es':
            texto = """🔥 **PRODUCTOS POPULARES - ENERO 2026**

📊 **Top 10 Productos Más Vendidos:**
1. **Vestidos Midi** - +67% ventas
2. **Pantalones Cargo** - +54% ventas
3. **Blusas Oversized** - +48% ventas
4. **Zapatillas Platform** - +45% ventas
5. **Bolsos Crossbody** - +42% ventas
6. **Cazadoras Cuero** - +38% ventas
7. **Jeans Mom Fit** - +35% ventas
8. **Camisetas Gráficas** - +32% ventas
9. **Pantalones Tiro Alto** - +30% ventas
10. **Sudaderas Oversized** - +28% ventas

💰 **Rangos de Precio Populares:**
- Económico: 10-25€ (alta rotación)
- Medio: 25-60€ (mejor margen)
- Premium: 60-120€ (menor competencia)

🎯 **Tip:**
Los vestidos midi y pantalones cargo tienen el mejor ROI."""
        elif idioma == 'it':
            texto = """🔥 **PRODOTTI POPOLARI - GENNAIO 2026**

� **Top 10 Prodotti Più Venduti:**
1. **Vestiti Midi** - +67% vendite
2. **Pantaloni Cargo** - +54% vendite
3. **Camicie Oversized** - +48% vendite
4. **Sneakers Platform** - +45% vendite
5. **Borse Crossbody** - +42% vendite
6. **Giacche Pelle** - +38% vendite
7. **Jeans Mom Fit** - +35% vendite
8. **T-Shirt Grafiche** - +32% vendite
9. **Pantaloni Vita Alta** - +30% vendite
10. **Felpa Oversized** - +28% vendite

💰 **Range Prezzi Popolari:**
- Economico: 10-25€ (alta rotazione)
- Medio: 25-60€ (miglior margine)
- Premium: 60-120€ (minore competizione)

🎯 **Tip:**
Vestiti midi e pantaloni cargo hanno il miglior ROI."""
        else:  # inglés
            texto = """🔥 **POPULAR PRODUCTS - JANUARY 2026**

📊 **Top 10 Best-Selling Products:**
1. **Midi Dresses** - +67% sales
2. **Cargo Pants** - +54% sales
3. **Oversized Blouses** - +48% sales
4. **Platform Sneakers** - +45% sales
5. **Crossbody Bags** - +42% sales
6. **Leather Jackets** - +38% sales
7. **Mom Fit Jeans** - +35% sales
8. **Graphic T-Shirts** - +32% sales
9. **High Waist Pants** - +30% sales
10. **Oversized Hoodies** - +28% sales

💰 **Popular Price Ranges:**
- Budget: 10-25€ (high turnover)
- Mid: 25-60€ (better margin)
- Premium: 60-120€ (less competition)

🎯 **Tip:**
Midi dresses and cargo pants have best ROI."""
    
    elif categoria == "precios":
        if idioma == 'es':
            texto = """📈 **PRECIOS DEL MERCADO - ENERO 2026**

💰 **Análisis por Categoría:**

**Ropa Día:**
- Rango óptimo: 15-35€
- Precio promedio: 22€
- Margen recomendado: 50-70%

**Ropa Noche:**
- Rango óptimo: 25-80€
- Precio promedio: 42€
- Margen recomendado: 60-80%

**Calzado:**
- Rango óptimo: 20-60€
- Precio promedio: 35€
- Margen recomendado: 40-70%

**Bolsos:**
- Rango óptimo: 25-90€
- Precio promedio: 48€
- Margen recomendado: 50-85%

📊 **Estrategia de Precios:**
- Precios redondos (19€, 24€) venden 30% más
- Descuentos de 10-20% aumentan conversión
- Envío gratis a partir de 50€ duplica ventas

🎯 **Consejo:**
Usa precios psicológicos y ofrece bundles."""
        elif idioma == 'it':
            texto = """� **PREZZI DI MERCATO - GENNAIO 2026**

💰 **Analisi per Categoria:**

**Abbigliamento Giorno:**
- Range ottimale: 15-35€
- Prezzo medio: 22€
- Margine raccomandato: 50-70%

**Abbigliamento Sera:**
- Range ottimale: 25-80€
- Prezzo medio: 42€
- Margine raccomandato: 60-80%

**Scarpe:**
- Range ottimale: 20-60€
- Prezzo medio: 35€
- Margine raccomandato: 40-70%

**Borse:**
- Range ottimale: 25-90€
- Prezzo medio: 48€
- Margine raccomandato: 50-85%

📊 **Strategia Prezzi:**
- Prezzi tondi (19€, 24€) vendono 30% di più
- Sconti 10-20% aumentano conversione
- Spedizione gratuita da 50€ raddoppia vendite

🎯 **Consiglio:**
Usa prezzi psicologici e offri bundle."""
        else:  # inglés
            texto = """📈 **MARKET PRICES - JANUARY 2026**

� **Analysis by Category:**

**Day Wear:**
- Optimal range: 15-35€
- Average price: 22€
- Recommended margin: 50-70%

**Night Wear:**
- Optimal range: 25-80€
- Average price: 42€
- Recommended margin: 60-80%

**Shoes:**
- Optimal range: 20-60€
- Average price: 35€
- Recommended margin: 40-70%

**Bags:**
- Optimal range: 25-90€
- Average price: 48€
- Recommended margin: 50-85%

📊 **Pricing Strategy:**
- Round prices (19€, 24€) sell 30% more
- 10-20% discounts increase conversion
- Free shipping from 50€ doubles sales

🎯 **Advice:**
Use psychological pricing and offer bundles."""
    
    elif categoria == "estilos":
        if idioma == 'es':
            texto = """🌟 **ESTILOS DE TEMPORADA - INVIERNO 2026**

🔥 **Tendencias Dominantes:**

**1. Y2K Revival**
- Estética de los años 2000
- Colores vibrantes y metálicos
- Minifaldas y crop tops

**2. Dark Academia**
- Colores oscuros y tierra
- Prendas estructuradas
- Estilo universitario vintage

**3. Cottagecore**
- Estética rústica y natural
- Estampados florales
- Tejidos orgánicos

**4. Minimalismo Escandinavo**
- Colores neutros
- Líneas limpias
- Funcionalidad

**5. Streetwear Deportivo**
- Comodidad y estilo
- Logos y gráficos
- Zapatillas y sudaderas

📊 **Colores del Mes:**
- Negro clásico (35%)
- Gris athleisure (25%)
- Marrón tierra (20%)
- Verde bosque (12%)
- Burdeos (8%)

🎯 **Tip:**
Combina tendencias para looks únicos."""
        elif idioma == 'it':
            texto = """🌟 **STILI DI STAGIONE - INVERNO 2026**

� **Tendenze Dominanti:**

**1. Y2K Revival**
- Estetica anni 2000
- Colori vivaci e metallici
- Minigonne e crop top

**2. Dark Academia**
- Colori scuri e terra
- Capi strutturati
- Stile universitario vintage

**3. Cottagecore**
- Estetica rustica e naturale
- Stampati floreali
- Tessuti organici

**4. Minimalismo Scandinavo**
- Colori neutri
- Linee pulite
- Funzionalità

**5. Streetwear Sportivo**
- Comodità e stile
- Loghi e grafici
- Sneakers e felpa

📊 **Colori del Mese:**
- Nero classico (35%)
- Grigio athleisure (25%)
- Marrone terra (20%)
- Verde bosco (12%)
- Bordeaux (8%)

🎯 **Tip:**
Combina tendenze per look unici."""
        else:  # inglés
            texto = """🌟 **SEASONAL STYLES - WINTER 2026**

� **Dominant Trends:**

**1. Y2K Revival**
- 2000s aesthetic
- Vibrant and metallic colors
- Mini skirts and crop tops

**2. Dark Academia**
- Dark and earth tones
- Structured pieces
- Vintage university style

**3. Cottagecore**
- Rustic and natural aesthetic
- Floral prints
- Organic fabrics

**4. Scandinavian Minimalism**
- Neutral colors
- Clean lines
- Functionality

**5. Athletic Streetwear**
- Comfort and style
- Logos and graphics
- Sneakers and hoodies

📊 **Colors of the Month:**
- Classic black (35%)
- Athleisure gray (25%)
- Earth brown (20%)
- Forest green (12%)
- Burgundy (8%)

🎯 **Tip:**
Mix trends for unique looks."""
    
    else:  # tips
        if idioma == 'es':
            texto = """� **TIPS DE VENTA - ENERO 2026**

🚀 **Estrategias Probadas:**

**1. Fotografía Profesional**
- Usa luz natural (ventana)
- Fondos neutros y limpios
- Múltiples ángulos (frontal, lateral, detalle)
- Incluye referencia de escala (moneda, mano)

**2. Descripciones Irresistibles**
- Menciona marca, talla, estado
- Incluye medidas exactas
- Usa palabras clave buscadas
- Añade contexto de uso

**3. Precios Inteligentes**
- Investiga productos similares
- Usa precios psicológicos (19€ vs 20€)
- Ofrece descuentos por volumen
- Envío gratis estratégico

**4. Timing Perfecto**
- Publica domingos y jueves (+40% vistas)
- Responde en menos de 2 horas
- Renueva publicaciones cada 3 días
- Usa hashtags de tendencia

**5. Servicio Excelente**
- Despacha en 24-48 horas
- Empaquetado profesional
- Comunicación proactiva
- Pide valoraciones positivas

📈 **Métricas de Éxito:**
- Tasa de respuesta >90%
- Tiempo de despacho <48h
- Valoración promedio >4.5⭐
- Tasa de conversión >15%

🎯 **Consejo Final:**
La consistencia es clave - publica regularmente."""
        elif idioma == 'it':
            texto = """💡 **CONSIGLI VENDITA - GENNAIO 2026**

🚀 **Strategie Provate:**

**1. Fotografia Professionale**
- Usa luce naturale (finestra)
- Sfondi neutri e puliti
- Angoli multipli (frontale, laterale, dettaglio)
- Includi riferimento scala (moneta, mano)

**2. Descrizioni Irresistibili**
- Menziona marca, taglia, stato
- Includi misure esatte
- Usa parole chiave cercate
- Aggiungi contesto d'uso

**3. Prezzi Intelligenti**
- Ricerca prodotti simili
- Usa prezzi psicologici (19€ vs 20€)
- Offri sconti volume
- Spedizione gratuita strategica

**4. Timing Perfetto**
- Pubblica domenica e giovedì (+40% visualizzazioni)
- Rispondi in meno di 2 ore
- Rinnova pubblicazioni ogni 3 giorni
- Usa hashtag di tendenza

**5. Servizio Eccellente**
- Spedisci in 24-48 ore
- Imballaggio professionale
- Comunicazione proattiva
- Chiedi valutazioni positive

📈 **Metriche Successo:**
- Tasso risposta >90%
- Tempo spedizione <48h
- Valutazione media >4.5⭐
- Tasso conversione >15%

🎯 **Consiglio Finale:**
La costanza è chiave - pubblica regolarmente."""
        else:  # inglés
            texto = """💡 **SALES TIPS - JANUARY 2026**

🚀 **Proven Strategies:**

**1. Professional Photography**
- Use natural light (window)
- Clean, neutral backgrounds
- Multiple angles (front, side, detail)
- Include scale reference (coin, hand)

**2. Irresistible Descriptions**
- Mention brand, size, condition
- Include exact measurements
- Use searched keywords
- Add usage context

**3. Smart Pricing**
- Research similar products
- Use psychological pricing (19€ vs 20€)
- Offer volume discounts
- Strategic free shipping

**4. Perfect Timing**
- Post Sundays and Thursdays (+40% views)
- Respond within 2 hours
- Refresh listings every 3 days
- Use trending hashtags

**5. Excellent Service**
- Ship within 24-48 hours
- Professional packaging
- Proactive communication
- Request positive reviews

📈 **Success Metrics:**
- Response rate >90%
- Shipping time <48h
- Average rating >4.5⭐
- Conversion rate >15%

🎯 **Final Advice:**
Consistency is key - post regularly."""
    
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
    
    if idioma == 'es':
        consejos_fotos = [
            "📸 **CONSEJO FOTOS - ILUMINACIÓN**\n\n💡 Usa luz natural cerca de una ventana. Evita flash directo. La mejor hora es 10-11am o 3-4pm. Sombra suave crea menos reflejos.",
            "📸 **CONSEJO FOTOS - ÁNGULOS**\n\n💡 Toma 5 fotos: frontal, espalda, lateral izquierdo, lateral derecho, y detalle. Muestra la prenda puesta en una persona si es posible.",
            "📸 **CONSEJO FOTOS - FONDOS**\n\n💡 Usa fondos neutros: pared blanca, gris claro, o textura suave. Evita fondos desordenados. Una cama hecha funciona perfecto.",
            "📸 **CONSEJO FOTOS - DETALLES**\n\n💡 Acerca la cámara para mostrar etiquetas, costuras, texturas. Incluye una moneda o tarjeta para referencia de escala.",
            "📸 **CONSEJO FOTOS - EDITING**\n\n💡 Aumenta brillo ligeramente (+10%). Satura colores moderadamente (+15%). Recorta para eliminar espacios vacíos."
        ]
        
        consejos_descripciones = [
            "📝 **CONSEJO DESCRIPCIONES - ESTRUCTURA**\n\n💡 Comienza con marca + tipo + talla. Sigue con estado y características clave. Termina con material y medidas.",
            "📝 **CONSEJO DESCRIPCIONES - PALABRAS CLAVE**\n\n💡 Usa: 'nuevo', 'como nuevo', 'versátil', 'elegante', 'cómodo', 'moda', 'tendencia', 'impecable'.",
            "📝 **CONSEJO DESCRIPCIONES - MEDIDAS**\n\n💡 Incluye: Largo, ancho de hombros, manga, cadera. Para pantalones: cintura, cadera, largo, tiro interno.",
            "📝 **CONSEJO DESCRIPCIONES - OCASIÓN**\n\n💡 Menciona para qué es ideal: 'perfecto para oficina', 'ideal para eventos', 'casual para fin de semana'.",
            "📝 **CONSEJO DESCRIPCIONES - ESTADO**\n\n💡 Sé honesto: 'pequeño desgaste', 'uso moderado', 'como nuevo', 'nunca usado'. Incluye fotos de cualquier imperfección."
        ]
        
        consejos_precios = [
            "💰 **CONSEJO PRECIOS - INVESTIGACIÓN**\n\n💡 Busca 5 productos similares. Calcula promedio. Precio tu producto 10-20% debajo del más barato para vender rápido.",
            "💰 **CONSEJO PRECIOS - PSICOLOGÍA**\n\n💡 Usa 19€ en vez de 20€. 24€ en vez de 25€. Los números impares parecen más bajos y atractivos.",
            "💰 **CONSEJO PRECIOS - MARGEN**\n\n💡 Para ropa: 50-70% sobre precio compra. Para calzado: 40-60%. Para bolsos: 60-85%. Ajusta según marca y estado.",
            "💰 **CONSEJO PRECIOS - TEMPORADA**\n\n💡 Abrigos +30% en invierno. Vestidos +25% en primavera. Sudaderas +20% en otoño. Adaptar a demanda.",
            "💰 **CONSEJO PRECIOS - DESCUENTOS**\n\n💡 Ofrece 10% descuento en compras múltiples. Envío gratis en pedidos >50€. Crea bundles para aumentar valor."
        ]
        
        consejos_seo = [
            "🔍 **CONSEJO SEO - TÍTULO**\n\n💡 Formato: [Marca] [Tipo] [Talla] [Color]. Ej: 'Zara Vestido M Negro'. Incluye palabras clave que la gente busca.",
            "🔍 **CONSEJO SEO - DESCRIPCIÓN**\n\n💡 Repite palabras clave 2-3 veces. Usa sinónimos: 'vestido' y 'vestido elegante'. Menciona temporada y estilo.",
            "🔍 **CONSEJO SEO - HASHTAGS**\n\n#vinted #[marca] #[tipo] #[color] #moda #segundamano #vender #[ciudad] #enviogratis",
            "🔍 **CONSEJO SEO - CATEGORÍA**\n\n💡 Elige la categoría más específica. 'Vestidos largos' es mejor que 'Vestidos'. 'Zapatillas deportivas' mejor que 'Calzado'.",
            "🔍 **CONSEJO SEO - VISIBILIDAD**\n\n💡 Publica domingos 2-4pm. Renueva cada 3-4 días. Responde mensajes en menos de 1 hora para mejor ranking."
        ]
        
        consejos_valoracion = [
            "⭐ **CONSEJO VALORACIÓN - RESPUESTA**\n\n💡 Responde en menos de 30 minutos. Sé amable y profesional. Contesta todas las preguntas honestamente.",
            "⭐ **CONSEJO VALORACIÓN - EMPAQUE**\n\n💡 Usa bolsas de regalo. Incluye nota de agradecimiento. Dobla la prenda cuidadosamente. Protege del clima.",
            "⭐ **CONSEJO VALORACIÓN - ENVÍO**\n\n💡 Despacha en 24-48 horas. Proporciona número de seguimiento. Comunica cualquier demora proactivamente.",
            "⭐ **CONSEJO VALORACIÓN - POST-VENTA**\n\n💡 Pide valoración amablemente. Menciona que aprecias su negocio. Responde a cualquier feedback negativo constructivamente.",
            "⭐ **CONSEJO VALORACIÓN - CONFLICTOS**\n\n💡 Ofrece reembolso si hay error. Sé flexible con devoluciones. Prioriza satisfacción del cliente."
        ]
        
        consejos_arrays = {
            'fotos': consejos_fotos,
            'descripciones': consejos_descripciones,
            'precios': consejos_precios,
            'seo': consejos_seo,
            'valoracion': consejos_valoracion
        }
        
    elif idioma == 'it':
        consejos_fotos = [
            "📸 **CONSIGLIO FOTO - LUCE**\n\n💡 Usa luce naturale vicino a una finestra. Evita flash diretto. L'ora migliore è 10-11am o 3-4pm. Ombra leggera crea meno riflessi.",
            "📸 **CONSIGLIO FOTO - ANGOLI**\n\n💡 Scatta 5 foto: frontale, retro, lato sinistro, lato destro, e dettaglio. Mostra il capo indossato se possibile.",
            "📸 **CONSIGLIO FOTO - SFONDI**\n\n💡 Usa sfondi neutri: parete bianca, grigio chiaro, o texture leggera. Evita sfondi disordinati. Un letto fatto funziona perfettamente.",
            "📸 **CONSIGLIO FOTO - DETTAGLI**\n\n💡 Avvicina la fotocamera per mostrare etichette, cuciture, texture. Includi una moneta o carta per riferimento scala.",
            "📸 **CONSIGLIO FOTO - EDITING**\n\n💡 Aumenta luminosità leggermente (+10%). Satura colori moderatamente (+15%). Ritaglia per eliminare spazi vuoti."
        ]
        
        consejos_descripciones = [
            "📝 **CONSIGLIO DESCRIZIONI - STRUTTURA**\n\n💡 Inizia con marca + tipo + taglia. Segui con stato e caratteristiche chiave. Termina con materiale e misure.",
            "📝 **CONSIGLIO DESCRIZIONI - PAROLE CHIAVE**\n\n💡 Usa: 'nuovo', 'come nuovo', 'versatile', 'elegante', 'comodo', 'moda', 'tendenza', 'impeccabile'.",
            "📝 **CONSIGLIO DESCRIZIONI - MISURE**\n\n💡 Includi: Lunghezza, spalle, manica, fianchi. Per pantaloni: vita, fianchi, lunghezza, interno gamba.",
            "📝 **CONSIGLIO DESCRIZIONI - OCCASIONE**\n\n💡 Menziona per cosa è ideale: 'perfetto per ufficio', 'ideale per eventi', 'casuale per weekend'.",
            "📝 **CONSIGLIO DESCRIZIONI - STATO**\n\n💡 Sii onesto: 'piccolo deterioro', 'uso moderato', 'come nuovo', 'mai usato'. Includi foto di qualsiasi imperfezione."
        ]
        
        consejos_precios = [
            "💰 **CONSIGLIO PREZZI - RICERCA**\n\n💡 Cerca 5 prodotti simili. Calcola media. Prezza il tuo prodotto 10-20% sotto il più economico per vendere velocemente.",
            "💰 **CONSIGLIO PREZZI - PSICOLOGIA**\n\n💡 Usa 19€ invece di 20€. 24€ invece di 25€. I numeri dispari sembrano più bassi e attraenti.",
            "💰 **CONSIGLIO PREZZI - MARGINE**\n\n💡 Per abbigliamento: 50-70% su prezzo acquisto. Per scarpe: 40-60%. Per borse: 60-85%. Adatta secondo marca e stato.",
            "💰 **CONSIGLIO PREZZI - STAGIONE**\n\n💡 Cappotti +30% in inverno. Vestiti +25% in primavera. Felpa +20% in autunno. Adatta a domanda.",
            "💰 **CONSIGLIO PREZZI - SCONTI**\n\n💡 Offri 10% sconto su acquisti multipli. Spedizione gratuita su ordini >50€. Crea bundle per aumentare valore."
        ]
        
        consejos_seo = [
            "🔍 **CONSIGLIO SEO - TITOLO**\n\n💡 Formato: [Marca] [Tipo] [Taglia] [Colore]. Es: 'Zara Vestito M Nero'. Includi parole chiave che la gente cerca.",
            "🔍 **CONSIGLIO SEO - DESCRIZIONE**\n\n💡 Ripeti parole chiave 2-3 volte. Usa sinonimi: 'vestito' e 'vestito elegante'. Menziona stagione e stile.",
            "🔍 **CONSIGLIO SEO - HASHTAGS**\n\n#vinted #[marca] #[tipo] #[colore] #moda #secondamano #vendere #[città] #spedizionegratis",
            "🔍 **CONSIGLIO SEO - CATEGORIA**\n\n💡 Scegli la categoria più specifica. 'Vestiti lunghi' è meglio di 'Vestiti'. 'Sneakers sportive' meglio di 'Scarpe'.",
            "🔍 **CONSIGLIO SEO - VISIBILITÀ**\n\n💡 Pubblica domeniche 2-4pm. Rinnova ogni 3-4 giorni. Rispondi messaggi in meno di 1 ora per miglior ranking."
        ]
        
        consejos_valoracion = [
            "⭐ **CONSIGLIO VALUTAZIONE - RISPOSTA**\n\n💡 Rispondi in meno di 30 minuti. Sii amichevole e professionale. Rispondi onestamente a tutte le domande.",
            "⭐ **CONSIGLIO VALUTAZIONE - IMBALLAGGIO**\n\n💡 Usa sacchetti regalo. Includi nota di ringraziamento. Piega il capo attentamente. Proteggi dal clima.",
            "⭐ **CONSIGLIO VALUTAZIONE - SPEDIZIONE**\n\n💡 Spedisci in 24-48 ore. Fornisci numero di tracciamento. Comunica qualsiasi ritardo proattivamente.",
            "⭐ **CONSIGLIO VALUTAZIONE - POST-VENDITA**\n\n💡 Chiedi valutazione gentilmente. Menziona che apprezzi il loro business. Rispondi a qualsiasi feedback negativo costruttivamente.",
            "⭐ **CONSIGLIO VALUTAZIONE - CONFLITTI**\n\n💡 Offri rimborso se c'è errore. Sii flessibile con resi. Priorizza soddisfazione cliente."
        ]
        
        consejos_arrays = {
            'fotos': consejos_fotos,
            'descripciones': consejos_descripciones,
            'precios': consejos_precios,
            'seo': consejos_seo,
            'valoracion': consejos_valoracion
        }
        
    else:  # inglés
        consejos_fotos = [
            "📸 **PHOTO TIP - LIGHTING**\n\n💡 Use natural light near a window. Avoid direct flash. Best time is 10-11am or 3-4pm. Soft shade creates less reflections.",
            "📸 **PHOTO TIP - ANGLES**\n\n💡 Take 5 photos: front, back, left side, right side, and detail. Show item on a person if possible.",
            "📸 **PHOTO TIP - BACKGROUNDS**\n\n💡 Use neutral backgrounds: white wall, light gray, or light texture. Avoid cluttered backgrounds. A made bed works perfectly.",
            "📸 **PHOTO TIP - DETAILS**\n\n💡 Get close to show tags, stitching, texture. Include a coin or card for scale reference.",
            "📸 **PHOTO TIP - EDITING**\n\n💡 Increase brightness slightly (+10%). Saturate colors moderately (+15%). Crop to remove empty space."
        ]
        
        consejos_descripciones = [
            "📝 **DESCRIPTION TIP - STRUCTURE**\n\n💡 Start with brand + type + size. Follow with condition and key features. End with material and measurements.",
            "📝 **DESCRIPTION TIP - KEYWORDS**\n\n💡 Use: 'new', 'like new', 'versatile', 'elegant', 'comfortable', 'fashion', 'trendy', 'impeccable'.",
            "📝 **DESCRIPTION TIP - MEASUREMENTS**\n\n💡 Include: Length, shoulder width, sleeve length, hip width. For pants: waist, hip, length, inseam.",
            "📝 **DESCRIPTION TIP - OCCASION**\n\n💡 Mention what it's perfect for: 'perfect for office', 'ideal for events', 'casual for weekend'.",
            "📝 **DESCRIPTION TIP - CONDITION**\n\n💡 Be honest: 'minor wear', 'moderate use', 'like new', 'never worn'. Include photos of any flaws."
        ]
        
        consejos_precios = [
            "💰 **PRICING TIP - RESEARCH**\n\n💡 Find 5 similar items. Calculate average. Price your item 10-20% below lowest to sell fast.",
            "💰 **PRICING TIP - PSYCHOLOGY**\n\n💡 Use 19€ instead of 20€. 24€ instead of 25€. Odd numbers seem lower and more attractive.",
            "💰 **PRICING TIP - MARGIN**\n\n💡 For clothing: 50-70% over purchase price. For shoes: 40-60%. For bags: 60-85%. Adjust based on brand and condition.",
            "💰 **PRICING TIP - SEASON**\n\n💡 Coats +30% in winter. Dresses +25% in spring. Hoodies +20% in fall. Adapt to demand.",
            "💰 **PRICING TIP - DISCOUNTS**\n\n💡 Offer 10% discount on multiple purchases. Free shipping on orders >50€. Create bundles to increase value."
        ]
        
        consejos_seo = [
            "🔍 **SEO TIP - TITLE**\n\n💡 Format: [Brand] [Type] [Size] [Color]. Example: 'Zara Dress M Black'. Include keywords people search for.",
            "🔍 **SEO TIP - DESCRIPTION**\n\n💡 Repeat keywords 2-3 times. Use synonyms: 'dress' and 'elegant dress'. Mention season and style.",
            "🔍 **SEO TIP - HASHTAGS**\n\n#vinted #[brand] #[type] #[color] #fashion #secondhand #selling #[city] #freeshipping",
            "🔍 **SEO TIP - CATEGORY**\n\n💡 Choose most specific category. 'Long dresses' is better than 'Dresses'. 'Athletic sneakers' better than 'Shoes'.",
            "🔍 **SEO TIP - VISIBILITY**\n\n💡 Post Sundays 2-4pm. Refresh every 3-4 days. Respond to messages within 1 hour for better ranking."
        ]
        
        consejos_valoracion = [
            "⭐ **RATING TIP - RESPONSE**\n\n💡 Respond within 30 minutes. Be friendly and professional. Answer all questions honestly.",
            "⭐ **RATING TIP - PACKAGING**\n\n💡 Use gift bags. Include thank you note. Fold item carefully. Protect from weather.",
            "⭐ **RATING TIP - SHIPPING**\n\n💡 Ship within 24-48 hours. Provide tracking number. Communicate any delays proactively.",
            "⭐ **RATING TIP - POST-SALE**\n\n💡 Ask for review politely. Mention you appreciate their business. Respond to any negative feedback constructively.",
            "⭐ **RATING TIP - CONFLICTS**\n\n💡 Offer refund if there's a mistake. Be flexible with returns. Prioritize customer satisfaction."
        ]
        
        consejos_arrays = {
            'fotos': consejos_fotos,
            'descripciones': consejos_descripciones,
            'precios': consejos_precios,
            'seo': consejos_seo,
            'valoracion': consejos_valoracion
        }
    
    texto = random.choice(consejos_arrays.get(categoria, consejos_arrays['fotos']))
    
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
    
    if idioma == 'es':
        frases_diarias = [
            "🌅 **FRASE DIARIA**\n\n💪 'El éxito de hoy es el resultado de la disciplina de ayer.'\n\n🎯 Cada venta es un paso hacia tu meta.",
            "🌅 **FRASE DIARIA**\n\n🚀 'No esperes la oportunidad, créala.'\n\n🎯 Tu momento para brillar es ahora.",
            "🌅 **FRASE DIARIA**\n\n⚡ 'El único límite es el que te pones tú mismo.'\n\n🎯 Rompe tus barreras mentales.",
            "🌅 **FRASE DIARIA**\n\n🔥 'El fracaso es el éxito en progreso.'\n\n🎯 Cada error te acerca a la victoria.",
            "🌅 **FRASE DIARIA**\n\n💎 'La disciplina es el puente entre metas y logros.'\n\n🎯 Construye tu puente hacia el éxito.",
            "🌅 **FRASE DIARIA**\n\n🌟 'Sé el cambio que quieres ver en tus ventas.'\n\n🎯 Tu transformación comienza hoy.",
            "🌅 **FRASE DIARIA**\n\n🎯 'La acción elimina la duda sobre lo que es posible.'\n\n🎯 Hazlo ahora, pregunta después.",
            "🌅 **FRASE DIARIA**\n\n💪 'El éxito es la suma de pequeños esfuerzos repetidos.'\n\n🎯 Cada día cuenta."
        ]
        
        frases_mentalidad = [
            "🧠 **MENTALIDAD VENDEDOR**\n\n🚀 'Piensa como un empresario, actúa como un vendedor.'\n\n💡 Tu actitud determina tu altitud.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n💎 'Tu negocio es un reflejo de tu mentalidad.'\n\n💡 Piensa grande, actúa grande.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n🔥 'Los problemas son oportunidades disfrazadas.'\n\n💡 Cada desafío es una lección.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n⚡ 'No vendes productos, vendes soluciones.'\n\n💡 Entiende las necesidades, ofrece valor.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n🌟 'Tu red es tu valor neto.'\n\n💡 Conecta con propósito, crece con intención.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n🎯 'El mercado no te debe nada, tú le debes valor.'\n\n💡 Sé indispensable, no intercambiable.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n💪 'La confianza es tu moneda más valiosa.'\n\n💡 Construye confianza, cierra ventas.",
            "🧠 **MENTALIDAD VENDEDOR**\n\n🚀 'Piensa en sistemas, no solo en ventas.'\n\n💡 Automatiza, escala, repite."
        ]
        
        frases_estrategias = [
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n⚡ 'La consistencia vence a la intensidad.'\n\n🎯 Pequeñas acciones diarias = grandes resultados.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n🔥 'La visibilidad crea oportunidades.'\n\n🎯 Sé visible, sé encontrado, sé elegido.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n💎 'El follow-up es donde está el dinero.'\n\n🎯 La persistencia paga dividendos.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n🌟 'Tu lista es tu activo más valioso.'\n\n🎯 Cultiva relaciones, cosecha ventas.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n⚡ 'La especialización genera riqueza.'\n\n🎯 Sé el mejor en algo, no mediocre en todo.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n🎯 'El valor precede a la venta.'\n\n💡 Demuestra valor, cierra tratos.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n💪 'El marketing es contar historias que venden.'\n\n🎯 Conecta emocionalmente, vende lógicamente.",
            "📈 **ESTRATEGIAS DE ÉXITO**\n\n🚀 'Los datos no mienten, las intuiciones a veces sí.'\n\n🎯 Mide, analiza, optimiza, repite."
        ]
        
        frases_historias = [
            "📚 **HISTORIAS DE ÉXITO**\n\n🌟 'Muchos empezaron donde tú estás ahora.'\n\n💪 Tu historia de éxito está siendo escrita.",
            "📚 **HISTORIAS DE ÉXITO**\n\n🔥 'Cada experto fue una vez un principiante.'\n\n💪 Tu experiencia es tu mejor maestra.",
            "📚 **HISTORIAS DE ÉXITO**\n\n💎 'El éxito no es final, el fracaso no es fatal.'\n\n💪 El valor está en continuar.",
            "📚 **HISTORIAS DE ÉXITO**\n\n🌟 'Las mejores historias tienen giros inesperados.'\n\n💪 Tu capítulo de éxito está por escribir.",
            "📚 **HISTORIAS DE ÉXITO**\n\n⚡ 'El 1% que no se rinde, consigue el 99% del éxito.'\n\n💪 Sé ese 1% inquebrantable.",
            "📚 **HISTORIAS DE ÉXITO**\n\n🎯 'Detrás de cada éxito hay miles de fracasos.'\n\n💪 Fracasa rápido, aprende más rápido.",
            "📚 **HISTORIAS DE ÉXITO**\n\n🚀 'El éxito es la suma de pequeños intentos.'\n\n💪 Cada intento te hace más fuerte.",
            "📚 **HISTORIAS DE ÉXITO**\n\n💪 'Las leyendas nunca siguen caminos trillados.'\n\n💡 Crea tu propio camino al éxito."
        ]
        
        frases_productividad = [
            "⏰ **TIPS PRODUCTIVIDAD**\n\n⏱️ 'El tiempo es tu recurso más valioso.'\n\n🎯 Organiza tu tiempo, multiplica tus ventas.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n🔥 'La energía, no el tiempo, es tu limitación real.'\n\n🎯 Gestiona tu energía, maximiza tu impacto.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n💎 'Haz primero lo más difícil, el resto será fácil.'\n\n🎯 Come esa rana en la mañana.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n🌟 'El enfoque profundo supera el trabajo multitarea.'\n\n🎯 Haz una cosa, hazla bien, termina.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n⚡ 'Tu mañana empieza la noche anterior.'\n\n🎯 Prepara hoy el éxito de mañana.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n🎯 'Las pausas estratégicas aumentan la productividad.'\n\n💡 Descansa para render más.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n💪 'Elimina distracciones, multiplica resultados.'\n\n🎯 Tu atención es tu superpoder.",
            "⏰ **TIPS PRODUCTIVIDAD**\n\n🚀 'Sistemas, no solo disciplina, crean consistencia.'\n\n🎯 Automatiza lo repetido, enfócate en lo importante."
        ]
        
        frases_arrays = {
            'diarias': frases_diarias,
            'mentalidad': frases_mentalidad,
            'estrategias': frases_estrategias,
            'historias': frases_historias,
            'productividad': frases_productividad
        }
        
    elif idioma == 'it':
        frases_diarias = [
            "🌅 **FRASE GIORNALIERA**\n\n💪 'Il successo di oggi è il risultato della disciplina di ieri.'\n\n🎯 Ogni vendita è un passo verso il tuo obiettivo.",
            "🌅 **FRASE GIORNALIERA**\n\n🚀 'Non aspettare l'opportunità, creala.'\n\n🎯 Il tuo momento di brillare è ora.",
            "🌅 **FRASE GIORNALIERA**\n\n⚡ 'L'unico limite è quello che ti poni tu stesso.'\n\n🎯 Rompi le tue barriere mentali.",
            "🌅 **FRASE GIORNALIERA**\n\n🔥 'Il fallimento è il successo in progresso.'\n\n🎯 Ogni errore ti avvicina alla vittoria.",
            "🌅 **FRASE GIORNALIERA**\n\n💎 'La disciplina è il ponte tra obiettivi e traguardi.'\n\n🎯 Costruisci il tuo ponte verso il successo.",
            "🌅 **FRASE GIORNALIERA**\n\n🌟 'Sii il cambiamento che vuoi vedere nelle tue vendite.'\n\n🎯 La tua trasformazione inizia oggi.",
            "🌅 **FRASE GIORNALIERA**\n\n🎯 'L'azione elimina il dubbio su ciò che è possibile.'\n\n🎯 Fallo ora, chiedi dopo.",
            "🌅 **FRASE GIORNALIERA**\n\n💪 'Il successo è la somma di piccoli sforzi ripetuti.'\n\n🎯 Ogni giorno conta."
        ]
        
        frases_mentalidad = [
            "🧠 **MENTALITÀ VENDITORE**\n\n🚀 'Pensa come un imprenditore, agisci come un venditore.'\n\n💡 Il tuo atteggiamento determina la tua altitudine.",
            "🧠 **MENTALITÀ VENDITORE**\n\n💎 'Il tuo business è un riflesso della tua mentalità.'\n\n💡 Pensa in grande, agisci in grande.",
            "🧠 **MENTALITÀ VENDITORE**\n\n🔥 'I problemi sono opportunità travestite.'\n\n💡 Ogni sfida è una lezione.",
            "🧠 **MENTALITÀ VENDITORE**\n\n⚡ 'Non vendi prodotti, vendi soluzioni.'\n\n💡 Capisci le necessità, offri valore.",
            "🧠 **MENTALITÀ VENDITORE**\n\n🌟 'La tua rete è il tuo valore netto.'\n\n💡 Connetti con scopo, cresci con intenzione.",
            "🧠 **MENTALITÀ VENDITORE**\n\n🎯 'Il mercato non ti deve nulla, tu gli devi valore.'\n\n💡 Sii indispensabile, non intercambiabile.",
            "🧠 **MENTALITÀ VENDITORE**\n\n💪 'La fiducia è la tua moneta più preziosa.'\n\n💡 Costruisci fiducia, chiudi vendite.",
            "🧠 **MENTALITÀ VENDITORE**\n\n🚀 'Pensa in sistemi, non solo in vendite.'\n\n💡 Automatizza, scala, ripeti."
        ]
        
        frases_estrategias = [
            "📈 **STRATEGIE SUCCESSO**\n\n⚡ 'La coerenza vince l'intensità.'\n\n🎯 Piccole azioni quotidiane = grandi risultati.",
            "📈 **STRATEGIE SUCCESSO**\n\n🔥 'La visibilità crea opportunità.'\n\n🎯 Sii visibile, sii trovato, sii scelto.",
            "📈 **STRATEGIE SUCCESSO**\n\n💎 'Il follow-up è dove sta il denaro.'\n\n🎯 La persistenza paga dividendi.",
            "📈 **STRATEGIE SUCCESSO**\n\n🌟 'La tua lista è il tuo asset più prezioso.'\n\n🎯 Coltiva relazioni, raccogli vendite.",
            "📈 **STRATEGIE SUCCESSO**\n\n⚡ 'La specializzazione genera ricchezza.'\n\n🎯 Sii il migliore in qualcosa, non mediocre in tutto.",
            "📈 **STRATEGIE SUCCESSO**\n\n🎯 'Il valore precede la vendita.'\n\n💡 Dimostra valore, chiudi affari.",
            "📈 **STRATEGIE SUCCESSO**\n\n💪 'Il marketing è raccontare storie che vendono.'\n\n🎯 Connetti emotivamente, vendi logicamente.",
            "📈 **STRATEGIE SUCCESSO**\n\n🚀 'I dati non mentono, le intuizioni a volte sì.'\n\n🎯 Misura, analizza, ottimizza, ripeti."
        ]
        
        frases_historias = [
            "📚 **STORIE SUCCESSO**\n\n🌟 'Molti hanno iniziato dove sei tu ora.'\n\n💪 La tua storia di successo sta sendo scritta.",
            "📚 **STORIE SUCCESSO**\n\n🔥 'Ogni esperto è stato una volta un principiante.'\n\n💪 La tua esperienza è la tua migliore maestra.",
            "📚 **STORIE SUCCESSO**\n\n💎 'Il successo non è finale, il fallimento non è fatale.'\n\n💪 Il valore sta nel continuare.",
            "📚 **STORIE SUCCESSO**\n\n🌟 'Le migliori storie hanno colpi di scena inaspettati.'\n\n💪 Il tuo capitolo di successo è da scrivere.",
            "📚 **STORIE SUCCESSO**\n\n⚡ 'L'1% che non si arrende, ottiene il 99% del successo.'\n\n💪 Sii quell'1% indistruttibile.",
            "📚 **STORIE SUCCESSO**\n\n🎯 'Dietro ogni successo ci sono migliaia di fallimenti.'\n\n💪 Fallisci veloce, impara più veloce.",
            "📚 **STORIE SUCCESSO**\n\n🚀 'Il successo è la somma di piccoli tentativi.'\n\n💪 Ogni tentativo ti rende più forte.",
            "📚 **STORIE SUCCESSO**\n\n💪 'Le leggende non seguono mai sentieri battuti.'\n\n💡 Crea il tuo sentiero verso il successo."
        ]
        
        frases_productividad = [
            "⏰ **TIPS PRODUTTIVITÀ**\n\n⏱️ 'Il tempo è la tua risorsa più preziosa.'\n\n🎯 Organizza il tuo tempo, moltiplica le tue vendite.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n🔥 'L'energia, non il tempo, è la tua vera limitazione.'\n\n🎯 Gestisci la tua energia, massimizza il tuo impatto.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n💎 'Fai prima il più difficile, il resto sarà facile.'\n\n🎯 Mangia quella rana al mattino.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n🌟 'Il focus profondo supera il multitasking.'\n\n🎯 Fai una cosa, falla bene, termina.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n⚡ 'La tua mattina inizia la sera prima.'\n\n🎯 Prepara oggi il successo di domani.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n🎯 'Le pause strategiche aumentano la produttività.'\n\n💡 Riposa per rendere di più.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n💪 'Elimina distrazioni, moltiplica risultati.'\n\n🎯 La tua attenzione è il tuo superpotere.",
            "⏰ **TIPS PRODUTTIVITÀ**\n\n🚀 'I sistemi, non solo la disciplina, creano coerenza.'\n\n🎯 Automatizza il ripetuto, concentrati sull'importante."
        ]
        
        frases_arrays = {
            'diarias': frases_diarias,
            'mentalidad': frases_mentalidad,
            'estrategias': frases_estrategias,
            'historias': frases_historias,
            'productividad': frases_productividad
        }
        
    else:  # inglés
        frases_diarias = [
            "🌅 **DAILY QUOTE**\n\n💪 'Today's success is yesterday's discipline.'\n\n🎯 Every sale is a step toward your goal.",
            "🌅 **DAILY QUOTE**\n\n🚀 'Don't wait for opportunity, create it.'\n\n🎯 Your time to shine is now.",
            "🌅 **DAILY QUOTE**\n\n⚡ 'The only limit is the one you set yourself.'\n\n🎯 Break your mental barriers.",
            "🌅 **DAILY QUOTE**\n\n🔥 'Failure is success in progress.'\n\n🎯 Every mistake brings you closer to victory.",
            "🌅 **DAILY QUOTE**\n\n💎 'Discipline is the bridge between goals and achievement.'\n\n🎯 Build your bridge to success.",
            "🌅 **DAILY QUOTE**\n\n🌟 'Be the change you want to see in your sales.'\n\n🎯 Your transformation starts today.",
            "🌅 **DAILY QUOTE**\n\n🎯 'Action removes doubt about what's possible.'\n\n🎯 Do it now, question later.",
            "🌅 **DAILY QUOTE**\n\n💪 'Success is the sum of repeated small efforts.'\n\n🎯 Every day counts."
        ]
        
        frases_mentalidad = [
            "🧠 **SELLER MINDSET**\n\n🚀 'Think like an entrepreneur, act like a seller.'\n\n💡 Your attitude determines your altitude.",
            "🧠 **SELLER MINDSET**\n\n💎 'Your business is a reflection of your mindset.'\n\n💡 Think big, act big.",
            "🧠 **SELLER MINDSET**\n\n🔥 'Problems are opportunities in disguise.'\n\n💡 Every challenge is a lesson.",
            "🧠 **SELLER MINDSET**\n\n⚡ 'You don't sell products, you sell solutions.'\n\n💡 Understand needs, offer value.",
            "🧠 **SELLER MINDSET**\n\n🌟 'Your network is your net worth.'\n\n💡 Connect with purpose, grow with intention.",
            "🧠 **SELLER MINDSET**\n\n🎯 'The market owes you nothing, you owe it value.'\n\n💡 Be indispensable, not interchangeable.",
            "🧠 **SELLER MINDSET**\n\n💪 'Trust is your most valuable currency.'\n\n💡 Build trust, close sales.",
            "🧠 **SELLER MINDSET**\n\n🚀 'Think in systems, not just sales.'\n\n💡 Automate, scale, repeat."
        ]
        
        frases_estrategias = [
            "📈 **SUCCESS STRATEGIES**\n\n⚡ 'Consistency beats intensity.'\n\n🎯 Small daily actions = big results.",
            "📈 **SUCCESS STRATEGIES**\n\n🔥 'Visibility creates opportunities.'\n\n🎯 Be visible, be found, be chosen.",
            "📈 **SUCCESS STRATEGIES**\n\n💎 'The follow-up is where the money is.'\n\n🎯 Persistence pays dividends.",
            "📈 **SUCCESS STRATEGIES**\n\n🌟 'Your list is your most valuable asset.'\n\n🎯 Cultivate relationships, harvest sales.",
            "📈 **SUCCESS STRATEGIES**\n\n⚡ 'Specialization generates wealth.'\n\n🎯 Be the best at something, not mediocre at everything.",
            "📈 **SUCCESS STRATEGIES**\n\n🎯 'Value precedes the sale.'\n\n💡 Demonstrate value, close deals.",
            "📈 **SUCCESS STRATEGIES**\n\n💪 'Marketing is telling stories that sell.'\n\n🎯 Connect emotionally, sell logically.",
            "📈 **SUCCESS STRATEGIES**\n\n🚀 'Data doesn't lie, intuition sometimes does.'\n\n🎯 Measure, analyze, optimize, repeat."
        ]
        
        frases_historias = [
            "📚 **SUCCESS STORIES**\n\n🌟 'Many started where you are now.'\n\n💪 Your success story is being written.",
            "📚 **SUCCESS STORIES**\n\n🔥 'Every expert was once a beginner.'\n\n💪 Your experience is your best teacher.",
            "📚 **SUCCESS STORIES**\n\n💎 'Success is not final, failure is not fatal.'\n\n💪 The value is in continuing.",
            "📚 **SUCCESS STORIES**\n\n🌟 'The best stories have unexpected twists.'\n\n💪 Your success chapter is yet to be written.",
            "📚 **SUCCESS STORIES**\n\n⚡ 'The 1% who don't quit get 99% of the success.'\n\n💪 Be that unbreakable 1%.",
            "📚 **SUCCESS STORIES**\n\n🎯 'Behind every success are thousands of failures.'\n\n💪 Fail fast, learn faster.",
            "📚 **SUCCESS STORIES**\n\n🚀 'Success is the sum of small attempts.'\n\n💪 Every attempt makes you stronger.",
            "📚 **SUCCESS STORIES**\n\n💪 'Legends never follow beaten paths.'\n\n💡 Create your own path to success."
        ]
        
        frases_productividad = [
            "⏰ **PRODUCTIVITY TIPS**\n\n⏱️ 'Time is your most valuable resource.'\n\n🎯 Organize your time, multiply your sales.",
            "⏰ **PRODUCTIVITY TIPS**\n\n🔥 'Energy, not time, is your real limitation.'\n\n🎯 Manage your energy, maximize your impact.",
            "⏰ **PRODUCTIVITY TIPS**\n\n💎 'Do the hardest thing first, the rest will be easy.'\n\n🎯 Eat that frog in the morning.",
            "⏰ **PRODUCTIVITY TIPS**\n\n🌟 'Deep focus beats multitasking.'\n\n🎯 Do one thing, do it well, finish.",
            "⏰ **PRODUCTIVITY TIPS**\n\n⚡ 'Your tomorrow starts the night before.'\n\n🎯 Prepare today for tomorrow's success.",
            "⏰ **PRODUCTIVITY TIPS**\n\n🎯 'Strategic breaks increase productivity.'\n\n💡 Rest to perform more.",
            "⏰ **PRODUCTIVITY TIPS**\n\n💪 'Eliminate distractions, multiply results.'\n\n🎯 Your attention is your superpower.",
            "⏰ **PRODUCTIVITY TIPS**\n\n🚀 'Systems, not just discipline, create consistency.'\n\n🎯 Automate the repetitive, focus on the important."
        ]
        
        frases_arrays = {
            'diarias': frases_diarias,
            'mentalidad': frases_mentalidad,
            'estrategias': frases_estrategias,
            'historias': frases_historias,
            'productividad': frases_productividad
        }
    
    texto = random.choice(frases_arrays.get(categoria, frases_arrays['diarias']))
    
    botones = MenuManager.get_botones_volver(idioma)
    reply_markup = InlineKeyboardMarkup(botones)
    
    try:
        await query.edit_message_text(texto, reply_markup=reply_markup)
    except Exception:
        pass

# Configuración principal
def main():
    """Función principal del bot"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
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

if __name__ == "__main__":
    main()
