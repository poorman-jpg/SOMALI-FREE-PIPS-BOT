import os
import logging
import asyncio
import random
import time
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram import InputMediaPhoto
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# Import menu modules
from menus.pocket_option import show_pocket_option_menu, handle_get_bot, handle_check_id, handle_support
from menus.binary_indicator import show_binary_indicator_menu, handle_make_payment_binary, handle_choose_payment_methods, handle_send_credentials
from menus.forex_indicator import show_forex_indicator_menu, handle_smart_algo, handle_infinity_algo
from menus.exchanging import show_exchanging_menu, handle_get_exchange_rates, handle_contact_exchange
from menus.signals import show_stock_signals_menu, show_otc_signals_menu, show_expiration_menu
from utils.message_helpers import send_new_message, edit_message_safely

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot token ka hel secrets-ka
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Global dictionary to track active signal tasks for each user
active_signal_tasks = {}

# Global set to store approved user IDs
approved_users = set()

# Global set to store approved Binomo users
approved_binomo_users = set()

# Global dictionary to store user's Pocket Option IDs
user_pocket_ids = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Start command handler"""
    # Check if it's from callback query or regular command
    if hasattr(update, 'callback_query') and update.callback_query:
        user = update.callback_query.from_user
        is_callback = True
    else:
        user = update.effective_user
        is_callback = False

    welcome_text = f"""📌 Welcome to SOMALI FREE PIPS BOT 📌

Your gateway to accurate and simplified trading signals – built for smart traders who want to grow!

🔹 Get real-time alerts for:
   - Pocket Option 📈
   - Binary & Forex Indicators 🧠

🛠 Choose the platform you trade with and start receiving signals tailored just for you.

💡 Smart trades begin with the right signals — let us help you stay ahead of the market.

👇 Select an option below to get started."""

    # Inline keyboard buttons
    keyboard = [
        [InlineKeyboardButton("📈 Pocket Option", callback_data='pocket_option')],
        [InlineKeyboardButton("🧠 Binary Indicator", callback_data='binary_indicator')],
        [InlineKeyboardButton("💹 Forex Indicator", callback_data='forex_indicator')],
        [InlineKeyboardButton("💱 Exchanging", callback_data='exchanging')],
        [InlineKeyboardButton("📈 Pocket Option Full Course", callback_data='pocket_option_full_course')],
        [InlineKeyboardButton("🎫 Send Ticket", callback_data='send_ticket')],
        [InlineKeyboardButton("🆘 Help", callback_data='help')]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    if is_callback:
        # If it's from callback, edit the existing message
        await update.callback_query.edit_message_caption(
            caption=welcome_text,
            reply_markup=reply_markup
        )
    else:
        # If it's from regular /start command, send new photo message
        with open('attached_assets/IMG_20250806_214348_522_1754506175902.jpg', 'rb') as photo:
            await update.message.reply_photo(
                photo=photo,
                caption=welcome_text,
                reply_markup=reply_markup
            )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Help command handler"""
    help_text = """🆘 SOMALI FREE PIPS BOT Help 🆘

🤖 Available Commands:
/start - Bot bilow oo trading options u hel

📊 Trading Platforms:
• Pocket Option - Binary options trading
• Binary Indicator - Technical analysis
• Forex Indicator - Currency market signals

🔔 How it works:
1. Choose your preferred platform
2. Receive real-time trading signals
3. Follow the signals for better profits
4. Manage your risk properly

💡 Pro Tips:
• Never risk more than 5% per trade
• Follow money management rules
• Use stop-loss always
• Stay disciplined

📞 Support: Contact admin for issues
👤 Owner: @the_owner_agent_service"""

    # Add back button to help
    keyboard = [
        [InlineKeyboardButton("↩️ Back", callback_data='back_to_menu')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Check if it's from callback query or regular command
    if hasattr(update, 'callback_query') and update.callback_query:
        await update.callback_query.edit_message_caption(
            caption=help_text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            help_text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline keyboard button clicks"""
    query = update.callback_query
    await query.answer()

    user_name = query.from_user.first_name

    # Route to appropriate menu handlers
    if query.data == 'pocket_option':
        await show_pocket_option_menu(query, context)
        return

    elif query.data == 'binary_indicator':
        await show_binary_indicator_menu(query, context)
        return

    elif query.data == 'forex_indicator':
        await show_forex_indicator_menu(query, context)
        return

    elif query.data == 'exchanging':
        await show_exchanging_menu(query, context)
        return

    elif query.data == 'stock_signals':
        await show_stock_signals_menu(query, context)
        return

    elif query.data == 'otc_signals':
        await show_otc_signals_menu(query, context)
        return

    # Handle submenu actions for Pocket Option
    elif query.data == 'get_bot':
        await handle_get_bot(query, context)
        return

    elif query.data == 'check_id':
        await handle_check_id(query, context)
        return

    elif query.data == 'support':
        await handle_support(query, context)
        return

    # Handle submenu actions for Binary Indicator
    elif query.data == 'make_payment_binary':
        await handle_make_payment_binary(query, context)
        return

    elif query.data == 'choose_payment_methods':
        await handle_choose_payment_methods(query, context)
        return

    elif query.data == 'send_credentials':
        await handle_send_credentials(query, context)
        return

    # Handle Binary Indicator payment methods
    elif query.data == 'payment_evc':
        from menus.binary_indicator import handle_payment_evc
        await handle_payment_evc(query, context)
        return

    elif query.data == 'payment_jeeb':
        from menus.binary_indicator import handle_payment_jeeb
        await handle_payment_jeeb(query, context)
        return

    elif query.data == 'payment_usdt':
        from menus.binary_indicator import handle_payment_usdt
        await handle_payment_usdt(query, context)
        return

    elif query.data == 'payment_waafi':
        from menus.binary_indicator import handle_payment_waafi
        await handle_payment_waafi(query, context)
        return

    # Handle submenu actions for Forex Indicator
    elif query.data == 'smart_algo':
        await handle_smart_algo(query, context)
        return

    elif query.data == 'infinity_algo':
        await handle_infinity_algo(query, context)
        return

    # Handle submenu actions for Exchanging
    elif query.data == 'get_exchange_rates':
        await handle_get_exchange_rates(query, context)
        return

    elif query.data == 'contact_exchange':
        await handle_contact_exchange(query, context)
        return

    # Handle Exchange service options
    elif query.data.startswith('exchange_'):
        from menus.exchanging import handle_exchange_service
        await handle_exchange_service(query, context)
        return

    # Handle signal expiration menus
    elif query.data == 'choose_expiration_stock':
        await show_expiration_menu(query, context, 'stock')
        return

    elif query.data == 'choose_expiration_otc':
        await show_expiration_menu(query, context, 'otc')
        return

    elif query.data == 'choose_winrate_menu':
        from menus.pocket_option import show_winrate_selection_menu
        await show_winrate_selection_menu(query, context)
        return

    elif query.data == 'back_to_menu':
        await start(update, context)
        return

    elif query.data == 'help':
        await help_command(update, context)
        return

    # Handle other existing functionality (keep original code for complex handlers)
    # Handle Pocket Option ID approval/rejection
    elif query.data.startswith('approve_id_'):
        user_id_to_approve = query.data.split('_')[2]
        pocket_id = query.data.split('_')[3]

        # Add user to approved users
        approved_users.add(int(user_id_to_approve))
        user_pocket_ids[int(user_id_to_approve)] = pocket_id

        # Notify user of approval
        try:
            total_approved = len(approved_users)
            # Send approval with direct trading dashboard access
            keyboard = [
                [InlineKeyboardButton("📈 Stock Signals", callback_data='stock_signals')],
                [InlineKeyboardButton("🔄 OTC Signals", callback_data='otc_signals')],
                [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await context.bot.send_message(
                chat_id=user_id_to_approve,
                text=f"""✅ ID APPROVED ✅

🎉 Congratulations! Your Pocket Option account has been verified!

💳 Your Pocket Option ID: {pocket_id}

You now have full access to our premium trading signals!

🚀 Available Features:
• 📈 Stock Market Signals
• 🔄 OTC Market Signals
• ⏰ Multiple Expiration Times (5s to 4hr)
• 🎯 Winrate Selection (60% to 95%+)
• 🚀 Live Signal Alerts

Choose your signal type below to get started:

📞 Support: @the_owner_agent_service""",
                reply_markup=reply_markup
            )

            # Update owner message
            total_approved = len(approved_users)
            await query.edit_message_text(
                f"""✅ ID APPROVED ✅

👤 User ID: {user_id_to_approve}
💳 Pocket Option ID: {pocket_id}
👥 Total Approved Users: {total_approved}

✅ User has been notified and given access to:
• Stock & OTC Signals
• All Expiration Times (5s-1hr)
• Winrate Selection (60%-85%+)
• Live Trading Dashboard

📞 User can now access full trading features!"""
            )
        except Exception as e:
            await query.edit_message_text(f"Error approving user: {e}")
        return

    elif query.data.startswith('reject_id_'):
        user_id_to_reject = query.data.split('_')[2]

        # Notify user of rejection
        try:
            await context.bot.send_message(
                chat_id=user_id_to_reject,
                text="""❌ ID REJECTED ❌

Your ID submission has been rejected.

🚫 Common rejection reasons:
• Insufficient deposit (minimum $50 required)
• Invalid or incorrect Pocket Option ID
• Account not verified or inactive
• Duplicate submission
• Account restricted by Pocket Option

✅ To get approved:
1. Ensure you've deposited at least $50
2. Verify your Pocket Option account is active
3. Double-check your ID is correct
4. Wait 24 hours before resubmitting
5. Contact support if you believe this is an error

📞 Contact Support: @the_owner_agent_service

💡 Tips:
• Your Pocket Option ID should be numeric
• Make sure your account is verified with Pocket Option
• Ensure you're using the correct trading platform
• Check that your deposit has been processed

You can resubmit your ID after addressing these issues."""
            )

            # Update owner message
            await query.edit_message_text(
                f"❌ ID REJECTED\n\nUser ID: {user_id_to_reject}\n\nUser has been notified with detailed rejection reasons."
            )
        except Exception as e:
            await query.edit_message_text(f"Error rejecting user: {e}")
        return

    elif query.data.startswith('ticket_reply_') or query.data.startswith('ticket_reject_') or query.data.startswith('ticket_approved_'):
        # Placeholder for ticket management callbacks
        pass

    elif query.data.startswith('approve_binary_'):
        user_id_to_approve = query.data.split('_')[2]

        # Add user to approved binary users (you can create a set like approved_users)
        # approved_binary_users.add(int(user_id_to_approve))

        # Notify user of approval
        try:
            await context.bot.send_message(
                chat_id=user_id_to_approve,
                text="✅ BINARY INDICATOR APPROVED ✅\n\nYour payment has been verified and approved!\n\nYour Binary Indicator access is now activated.\n\n📞 Support: @the_owner_agent_service"
            )

            # Update owner message
            await query.edit_message_text(
                f"✅ BINARY INDICATOR APPROVED\n\nUser ID: {user_id_to_approve}\n\nUser has been notified and access granted."
            )
        except Exception as e:
            await query.edit_message_text(f"Error approving binary user: {e}")
        return

    elif query.data.startswith('reject_binary_'):
        user_id_to_reject = query.data.split('_')[2]

        # Notify user of rejection
        try:
            await context.bot.send_message(
                chat_id=user_id_to_reject,
                text="❌ BINARY INDICATOR REJECTED ❌\n\nYour payment could not be verified.\n\nPlease contact support for assistance.\n\n📞 Contact Support: @the_owner_agent_service"
            )

            # Update owner message
            await query.edit_message_text(
                f"❌ BINARY INDICATOR REJECTED\n\nUser ID: {user_id_to_reject}\n\nUser has been notified."
            )
        except Exception as e:
            await query.edit_message_text(f"Error rejecting binary user: {e}")
        return

    elif query.data.startswith('approve_exchange_') or query.data.startswith('reject_exchange_'):
        # Placeholder for Exchange approval/rejection
        pass

    elif query.data == 'stop_signals':
        user_id = query.from_user.id
        user_name = query.from_user.first_name

        # Stop user signals by setting active to False
        if user_id in active_signal_tasks:
            active_signal_tasks[user_id]['active'] = False
            del active_signal_tasks[user_id]

        response = f"""⏸️ SIGNALS STOPPED ⏸️

{user_name}, your trading signals have been stopped.

You can restart them anytime by configuring your settings again.

Thank you for using our service! 📊"""

        keyboard = [
            [InlineKeyboardButton("🚀 Restart Signals", callback_data='signal_settings')],
            [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        if hasattr(query.message, 'photo') and query.message.photo:
            await query.edit_message_caption(caption=response, reply_markup=reply_markup)
        else:
            await query.edit_message_text(text=response, reply_markup=reply_markup)
        return

    elif query.data.startswith('binomo_') and ('scalp' in query.data or 'short' in query.data or 'medium' in query.data or 'long' in query.data or 'winrate' in query.data or 'signals' in query.data):
        # Placeholder for Binomo signal configuration and start/stop
        pass

    elif query.data.startswith('start_binomo_signals_') or query.data == 'stop_binomo_signals':
        # Placeholder for starting/stopping Binomo signals
        pass

    elif query.data == 'signal_settings' or query.data == 'settings':
        await show_signal_settings_menu(query, context)
        return

    elif query.data.startswith('set_type_'):
        signal_type = query.data.split('_')[2]
        context.user_data['selected_signal_type'] = signal_type
        await show_expiration_selection(query, context)
        return

    elif query.data.startswith('set_exp_'):
        expiration = query.data.split('_')[2]
        context.user_data['selected_expiration'] = expiration
        await show_winrate_selection(query, context)
        return

    elif query.data.startswith('set_winrate_'):
        winrate = query.data.split('_')[2]
        context.user_data['selected_winrate'] = winrate

        # Show confirmation that winrate is set
        signal_type = context.user_data.get('selected_signal_type', 'stock')
        expiration = context.user_data.get('selected_expiration', '5m')

        response = f"""✅ WINRATE SET ✅

Signal Type: {signal_type.upper()}
Expiration: {expiration}
Winrate: {winrate}%

Choose your next action:"""

        keyboard = [
            [InlineKeyboardButton("🚀 Start Signals", callback_data=f'start_{signal_type}_signals')],
            [InlineKeyboardButton("⏰ Change Expiration", callback_data=f'choose_expiration_{signal_type}')],
            [InlineKeyboardButton("🎯 Change Winrate", callback_data='choose_winrate_menu')],
            [InlineKeyboardButton("📈 Change Signal Type", callback_data='signal_settings')],
            [InlineKeyboardButton("↩️ Back to Signals Menu", callback_data='check_id')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        if hasattr(query.message, 'photo') and query.message.photo:
            await query.edit_message_caption(caption=response, reply_markup=reply_markup)
        else:
            await query.edit_message_text(text=response, reply_markup=reply_markup)
        return

    elif query.data.startswith('exp_'):
        # Handle expiration time selection (exp_5s_stock, exp_1m_otc, etc.)
        parts = query.data.split('_')
        if len(parts) >= 3:
            # Handle special cases like 1_5m (1.5m), otherwise join normally
            if parts[1] == '1' and parts[2] == '5m':
                expiration = '1.5m'
                signal_type = parts[3] if len(parts) > 3 else 'stock'
            elif len(parts) == 4 and parts[2] not in ['stock', 'otc']:
                expiration = f"{parts[1]}_{parts[2]}"
                signal_type = parts[3]
            else:
                expiration = parts[1]
                signal_type = parts[2] if parts[2] in ['stock', 'otc'] else parts[-1]

            context.user_data['selected_expiration'] = expiration
            context.user_data['selected_signal_type'] = signal_type

            # Show confirmation that expiration is set
            response = f"""✅ EXPIRATION TIME SET ✅

Signal Type: {signal_type.upper()}
Expiration: {expiration}

Choose your next action:"""

            keyboard = [
                [InlineKeyboardButton("🎯 Choose Winrate", callback_data='choose_winrate_menu')],
                [InlineKeyboardButton("🚀 Start Signals", callback_data=f'start_{signal_type}_signals')],
                [InlineKeyboardButton("↩️ Back to Signals Menu", callback_data='check_id')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            if hasattr(query.message, 'photo') and query.message.photo:
                await query.edit_message_caption(caption=response, reply_markup=reply_markup)
            else:
                await query.edit_message_text(text=response, reply_markup=reply_markup)
        return

    elif query.data == 'start_with_current_settings':
        await start_trading_signals(query, context)
        return

    elif query.data == 'start_stock_signals':
        context.user_data['selected_signal_type'] = 'stock'
        await start_trading_signals(query, context)
        return

    elif query.data == 'start_otc_signals':
        context.user_data['selected_signal_type'] = 'otc'
        await start_trading_signals(query, context)
        return

    elif query.data == 'reset_settings':
        context.user_data.clear()
        await show_signal_settings_menu(query, context)
        return

    elif query.data == 'waiting_next_signal':
        user_id = query.from_user.id
        if user_id in active_signal_tasks:
            signal_type = active_signal_tasks[user_id]['signal_type']
            expiration = active_signal_tasks[user_id]['expiration']
            winrate = active_signal_tasks[user_id]['winrate']

            response = f"""⏳ WAITING FOR NEXT SIGNAL... ⏳

Your signals are still ACTIVE!

📊 Current Settings:
• Type: {signal_type.upper()}
• Expiration: {expiration}
• Winrate: {winrate}%+

🔔 Next signal coming soon...
📈 Stay ready to trade!

💡 Tip: Keep your platform ready and follow proper money management!"""

            keyboard = [
                [InlineKeyboardButton("⏸️ Stop Signals", callback_data='stop_signals')],
                [InlineKeyboardButton("⚙️ Settings", callback_data='signal_settings')],
                [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            if hasattr(query.message, 'photo') and query.message.photo:
                await query.edit_message_caption(caption=response, reply_markup=reply_markup)
            else:
                await query.edit_message_text(text=response, reply_markup=reply_markup)
        return

    elif query.data.startswith('i_paid_evc_binary') or query.data.startswith('i_paid_jeeb_binary') or query.data.startswith('i_paid_usdt_binary') or query.data.startswith('i_paid_waafi_binary'):
        # Handle Binary Indicator payment confirmations
        payment_type = query.data.replace('i_paid_', '').replace('_binary', '').upper()
        user_name = query.from_user.first_name
        user_id = query.from_user.id
        username = query.from_user.username or "N/A"

        # Send payment notification to owner
        owner_id = "5806616340"

        payment_message = f"""💳 **BINARY INDICATOR PAYMENT RECEIVED** 💳

👤 **User Name:** {user_name}
🆔 **User ID:** `{user_id}`
👤 **Username:** [@{username}](https://t.me/{username})

💰 **Payment Method:** {payment_type}
💵 **Amount:** $30
🎯 **Service:** Binary Indicator (Lifetime Access)

---

Please process the exchange for this user after verifying the payment.

💡 **Quick Actions:**
• Click username to visit profile
• Tap User ID to copy it"""

        # Create approve/reject keyboard for owner
        owner_keyboard = [
            [InlineKeyboardButton("✅ Approve", callback_data=f'approve_binary_{user_id}')],
            [InlineKeyboardButton("❌ Reject", callback_data=f'reject_binary_{user_id}')]
        ]
        owner_reply_markup = InlineKeyboardMarkup(owner_keyboard)

        try:
            # Send to owner with approve/reject buttons
            await context.bot.send_message(
                chat_id=owner_id,
                text=payment_message,
                parse_mode='Markdown',
                reply_markup=owner_reply_markup
            )

            # Confirm to user
            await query.edit_message_caption(
                caption="✅ PAYMENT RECEIVED ✅\n\nYour payment has been submitted for verification.\n\n⏰ Processing Time: Within 24 hours\n\nYou will be notified once your Binary Indicator is activated.\n\n📞 Support: @the_owner_agent_service"
            )

        except Exception as e:
            await query.edit_message_caption(
                caption="❌ Sorry, there was an error processing your payment. Please try again later.",
                parse_mode='Markdown'
            )
        return

    elif query.data.startswith('copy_evc_') or query.data.startswith('copy_jeeb_') or query.data.startswith('copy_usdt_') or query.data.startswith('copy_waafi_') or query.data.startswith('copy_payeer_'):
        # Placeholder for copy button actions
        pass

    # Default message if no specific handler found (should ideally not happen with comprehensive routing)
    else:
        await query.edit_message_text(f"Received unknown callback data: {query.data}")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Echo farriin kasta oo la diro"""
    user_message = update.message.text
    user_name = update.effective_user.first_name
    user_id = update.effective_user.id
    username = update.effective_user.username or "N/A"

    # Check if user is waiting for ID submission
    if context.user_data.get('waiting_for_id_submission'):
        # Store the Pocket Option ID temporarily (will be moved to approved list when approved)
        context.user_data['submitted_pocket_id'] = user_message

        # Send ID submission to owner for approval
        owner_id = "5806616340"  # Owner's Telegram ID

        id_submission_message = "🆔 *NEW ID SUBMISSION* 🆔\n\n"
        id_submission_message += f"👤 *User Name:* {user_name}\n"
        id_submission_message += f"🆔 *Telegram ID:* `{user_id}`\n"
        id_submission_message += f"👤 *Username:* [@{username}](https://t.me/{username})\n\n"
        id_submission_message += f"💳 *Submitted Pocket Option ID:*\n`{user_message}`\n\n"
        id_submission_message += "---\n"
        id_submission_message += "Please review and approve or reject this ID submission.\n\n"
        id_submission_message += "💡 *Quick Actions:*\n"
        id_submission_message += "• Click username to visit profile\n"
        id_submission_message += "• Tap ID to copy it"

        # Create approve/reject keyboard for owner
        owner_keyboard = [
            [InlineKeyboardButton("✅ Approve", callback_data=f'approve_id_{user_id}_{user_message}')],
            [InlineKeyboardButton("❌ Reject", callback_data=f'reject_id_{user_id}')]
        ]
        owner_reply_markup = InlineKeyboardMarkup(owner_keyboard)

        try:
            # Send to owner with approve/reject buttons
            await context.bot.send_message(
                chat_id=owner_id,
                text=id_submission_message,
                parse_mode='Markdown',
                reply_markup=owner_reply_markup
            )

            # Confirm to user
            await update.message.reply_text(
                "✅ **ID SUBMITTED** ✅\n\nYour ID has been submitted for approval.\n\n⏰ **Processing Time:** Within 24 hours\n\nPlease wait for the owner's response.",
                parse_mode='Markdown'
            )

        except Exception as e:
            await update.message.reply_text(
                "❌ Sorry, there was an error submitting your ID. Please try again later.",
                parse_mode='Markdown'
            )
            logger.error(f"Error sending ID submission: {e}")

        # Reset user state
        context.user_data['waiting_for_id_submission'] = False
        return

    # Check if user is waiting for TradingView credentials
    if context.user_data.get('waiting_for_credentials'):
        # Forward credentials to admin
        admin_id = "5806616340"  # Admin's Telegram ID

        credentials_message = "👤 *NEW TRADINGVIEW CREDENTIALS* 👤\n\n"
        credentials_message += f"👤 *User:* {user_name}\n"
        credentials_message += f"🆔 *User ID:* `{user_id}`\n"
        credentials_message += f"👤 *Username:* [@{username}](https://t.me/{username})\n\n"
        credentials_message += f"📝 *TradingView Credentials:*\n{user_message}\n\n"
        credentials_message += "---\n"
        credentials_message += "Please activate the Binary Indicator for this user.\n\n"
        credentials_message += "💡 *Quick Actions:*\n"
        credentials_message += "• Click username to visit profile\n"
        credentials_message += "• Tap User ID to copy it"

        try:
            # Send to admin
            await context.bot.send_message(
                chat_id=admin_id,
                text=credentials_message,
                parse_mode='Markdown'
            )

            # Confirm to user
            await update.message.reply_text(
                "✅ **CREDENTIALS SUBMITTED** ✅\n\nYour TradingView credentials have been submitted to our team.\n\n⏰ **Activation Time:** Within 24 hours\n\nYou will be notified once your Binary Indicator is activated.\n\n📞 **Support:** @the_owner_agent_service",
                parse_mode='Markdown'
            )

        except Exception as e:
            await update.message.reply_text(
                "❌ Sorry, there was an error submitting your credentials. Please try again later.",
                parse_mode='Markdown'
            )
            logger.error(f"Error sending credentials: {e}")

        # Reset user state
        context.user_data['waiting_for_credentials'] = False
        return

    response = f"👋 {user_name}, waxaad qortay: *{user_message}*"
    await update.message.reply_text(response, parse_mode='Markdown')

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle photo messages for ticket submission"""
    user_name = update.effective_user.first_name
    user_id = update.effective_user.id

    # Check if user is in ticket submission mode
    if context.user_data.get('waiting_for_ticket_photo'):
        # Store the photo for ticket submission
        photo = update.message.photo[-1]  # Get highest resolution
        context.user_data['ticket_photo'] = photo.file_id
        context.user_data['waiting_for_ticket_photo'] = False
        context.user_data['waiting_for_ticket_message'] = True

        await update.message.reply_text(
            "📷 **SCREENSHOT RECEIVED** 📷\n\nNow please type your ticket message or description below:",
            parse_mode='Markdown'
        )
        return

    # Default response for photos not related to tickets
    await update.message.reply_text(
        f"📷 {user_name}, I received your photo. If you're trying to submit a ticket, please use the 'Send Ticket' button from the main menu.",
        parse_mode='Markdown'
    )

async def show_signal_settings_menu(query, context):
    """Show signal settings configuration menu"""
    response = """⚙️ SIGNAL SETTINGS ⚙️

Configure your trading signal preferences:

📊 Signal Type:
Choose between Stock or OTC signals

⏰ Expiration Time:
Select your preferred trade duration

🎯 Winrate Target:
Set your desired success rate

Choose a signal type to begin:"""

    keyboard = [
        [InlineKeyboardButton("📈 Stock Signals", callback_data='set_type_stock')],
        [InlineKeyboardButton("🔄 OTC Signals", callback_data='set_type_otc')],
        [InlineKeyboardButton("↩️ Back", callback_data='check_id')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text=response, reply_markup=reply_markup)

async def show_expiration_selection(query, context):
    """Show expiration time selection"""
    signal_type = context.user_data.get('selected_signal_type', 'stock')

    response = f"""⏰ CHOOSE EXPIRATION TIME - {signal_type.upper()} ⏰

Select your preferred expiration time:

🚀 Scalping (High Frequency):
• 5s - Quick scalp trades
• 30s - Short term momentum

⚡ Short Term:
• 1m - Fast moves
• 5m - Standard signals

🎯 Medium Term:
• 15m - Trend following
• 30m - Swing trades

🏆 Long Term:
• 1h - Position trades

Choose your expiration time:"""

    keyboard = [
        [InlineKeyboardButton("⚡ 5 seconds", callback_data='set_exp_5s')],
        [InlineKeyboardButton("🚀 30 seconds", callback_data='set_exp_30s')],
        [InlineKeyboardButton("📊 1 minute", callback_data='set_exp_1m')],
        [InlineKeyboardButton("🎯 5 minutes", callback_data='set_exp_5m')],
        [InlineKeyboardButton("📈 15 minutes", callback_data='set_exp_15m')],
        [InlineKeyboardButton("🏆 30 minutes", callback_data='set_exp_30m')],
        [InlineKeyboardButton("⭐ 1 hour", callback_data='set_exp_1h')],
        [InlineKeyboardButton("↩️ Back", callback_data='signal_settings')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text=response, reply_markup=reply_markup)

async def show_winrate_selection(query, context):
    """Show winrate selection"""
    signal_type = context.user_data.get('selected_signal_type', 'stock')
    expiration = context.user_data.get('selected_expiration', '5m')

    response = f"""🎯 SELECT WINRATE TARGET 🎯

Signal Type: {signal_type.upper()}
Expiration: {expiration}

Choose your target winrate:

💫 Conservative (Higher Accuracy):
• 80%+ winrate - Fewer but safer signals
• 85%+ winrate - Premium quality signals

⚡ Balanced (Moderate Risk):
• 75%+ winrate - Good balance of quantity/quality
• 70%+ winrate - More frequent signals

🚀 Aggressive (Higher Volume):
• 65%+ winrate - Maximum signal frequency
• 60%+ winrate - High volume trading

Select your preferred winrate:"""

    keyboard = [
        [InlineKeyboardButton("💎 85%+ Premium", callback_data='set_winrate_85')],
        [InlineKeyboardButton("⭐ 80%+ Conservative", callback_data='set_winrate_80')],
        [InlineKeyboardButton("📊 75%+ Balanced", callback_data='set_winrate_75')],
        [InlineKeyboardButton("⚡ 70%+ Moderate", callback_data='set_winrate_70')],
        [InlineKeyboardButton("🚀 65%+ Active", callback_data='set_winrate_65')],
        [InlineKeyboardButton("🔥 60%+ Maximum", callback_data='set_winrate_60')],
        [InlineKeyboardButton("↩️ Back", callback_data=f'set_type_{signal_type}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text=response, reply_markup=reply_markup)

async def show_start_signals_confirmation(query, context):
    """Show confirmation before starting signals"""
    signal_type = context.user_data.get('selected_signal_type', 'stock')
    expiration = context.user_data.get('selected_expiration', '5m')
    winrate = context.user_data.get('selected_winrate', '75')

    response = f"""✅ SIGNAL CONFIGURATION COMPLETE ✅

Your settings:
📊 Signal Type: {signal_type.upper()}
⏰ Expiration: {expiration}
🎯 Target Winrate: {winrate}%+

🔔 You will receive:
• Real-time entry signals
• Direction (CALL/PUT)
• Entry price recommendations
• Live market alerts

Ready to start receiving signals?"""

    keyboard = [
        [InlineKeyboardButton("🚀 Start Signals", callback_data='start_with_current_settings')],
        [InlineKeyboardButton("⚙️ Change Settings", callback_data='reset_settings')],
        [InlineKeyboardButton("↩️ Back", callback_data=f'set_exp_{expiration}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text=response, reply_markup=reply_markup)

async def start_trading_signals(query, context):
    """Start sending trading signals to user"""
    user_id = query.from_user.id
    user_name = query.from_user.first_name
    signal_type = context.user_data.get('selected_signal_type', 'stock')
    expiration = context.user_data.get('selected_expiration', '5m')
    winrate = context.user_data.get('selected_winrate', '75')

    # Store user in active signals
    active_signal_tasks[user_id] = {
        'signal_type': signal_type,
        'expiration': expiration,
        'winrate': winrate,
        'active': True,
        'task': None
    }

    response = f"""🎉 SIGNALS ACTIVATED! 🎉

Agent Service, your signals are now LIVE!

📊 Configuration:
• Type: {signal_type.upper()}
• Expiration: {expiration}
• Target Winrate: {winrate}%+

⚠️ You will now receive live trading signals.

💡 Signal Format:
📈 CALL/PUT Signal
💰 Asset: EUR/USD
🎯 Entry: 1.0850
⏰ Expiry: {expiration}
📊 Confidence: {winrate}%+

Good luck trading! 🚀"""

    keyboard = [
        [InlineKeyboardButton("⏸️ Stop Signals", callback_data='stop_signals')],
        [InlineKeyboardButton("⚙️ Settings", callback_data='signal_settings')],
        [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text=response, reply_markup=reply_markup)

    # Start sending signals to the user
    task = asyncio.create_task(send_live_signals(context.bot, user_id, signal_type, expiration, winrate))
    active_signal_tasks[user_id]['task'] = task

    logger.info(f"Started signal generation task for user {user_id}")

async def send_live_signals(bot, user_id, signal_type, expiration, winrate):
    """Send live trading signals to user"""
    logger.info(f"Starting signal generation for user {user_id} with type: {signal_type}, expiration: {expiration}, winrate: {winrate}")

    assets = {
        'stock': ['EUR/USD', 'GBP/USD', 'USD/JPY', 'AUD/USD', 'USD/CAD', 'NZD/USD', 'USD/CHF', 'EUR/GBP'],
        'otc': ['EUR/USD OTC', 'GBP/USD OTC', 'USD/JPY OTC', 'AUD/USD OTC', 'USD/CAD OTC', 'NZD/USD OTC']
    }

    directions = ['CALL 📈', 'PUT 📉']

    # Define signal intervals based on WINRATE (lower winrate = more signals, higher winrate = fewer signals)
    winrate_int = int(winrate)
    if winrate_int >= 85:
        base_interval = 600   # 10 minutes - Premium quality, fewer signals
    elif winrate_int >= 80:
        base_interval = 480   # 8 minutes - High quality
    elif winrate_int >= 75:
        base_interval = 360   # 6 minutes - Balanced quality
    elif winrate_int >= 70:
        base_interval = 240   # 4 minutes - Moderate frequency
    elif winrate_int >= 65:
        base_interval = 180   # 3 minutes - Active trading
    else:  # 60%
        base_interval = 120   # 2 minutes - Maximum frequency, many signals

    signal_count = 0

    # Send first signal immediately
    try:
        # Generate first signal
        asset = random.choice(assets[signal_type])
        direction = random.choice(directions)

        # Generate realistic entry prices
        if 'EUR/USD' in asset:
            entry_price = round(random.uniform(1.0800, 1.1200), 4)
        elif 'GBP/USD' in asset:
            entry_price = round(random.uniform(1.2500, 1.3000), 4)
        elif 'USD/JPY' in asset:
            entry_price = round(random.uniform(145.00, 150.00), 2)
        elif 'AUD/USD' in asset:
            entry_price = round(random.uniform(0.6500, 0.6900), 4)
        elif 'USD/CAD' in asset:
            entry_price = round(random.uniform(1.3500, 1.3900), 4)
        elif 'NZD/USD' in asset:
            entry_price = round(random.uniform(0.5900, 0.6200), 4)
        elif 'USD/CHF' in asset:
            entry_price = round(random.uniform(0.8800, 0.9200), 4)
        else:
            entry_price = round(random.uniform(0.8500, 1.2000), 4)

        signal_count += 1

        # Current time
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")

        # Determine signal type and visual elements
        is_call = 'CALL' in direction
        signal_type_text = "BUY" if is_call else "SELL"
        signal_emoji = "📈" if is_call else "📉"
        arrow_indicator = "⬆️" if is_call else "⬇️"

        # Determine category based on asset
        if 'OTC' in asset:
            category = "💱 Currency OTC" if any(pair in asset for pair in ['EUR/USD', 'GBP/USD', 'USD/JPY', 'AUD/USD', 'USD/CAD', 'NZD/USD', 'USD/CHF']) else "📊 Index OTC"
        else:
            category = "💱 Currency" if any(pair in asset for pair in ['EUR/USD', 'GBP/USD', 'USD/JPY', 'AUD/USD', 'USD/CAD', 'NZD/USD', 'USD/CHF']) else "📊 Index"

        # Generate analysis reason
        analysis_reasons = [
            "Resistance rejection", "Support bounce", "Trend continuation",
            "Breakout confirmed", "Bullish momentum", "Bearish momentum",
            "Technical reversal", "Volume spike", "Pattern completion",
            "Moving average cross", "RSI divergence", "Support breakout"
        ]
        analysis = random.choice(analysis_reasons)

        # Choose signal image based on direction
        if is_call:
            signal_image_path = 'attached_assets/buy_signal.jpg'
        else:
            signal_image_path = 'attached_assets/sell_signal.jpg'

        # Detailed signal message with all trading information
        signal_message = f"""⚡ BOT SIGNAL - {signal_type_text} ⚡

🧮 Asset: {asset}
📂 Category: {category}
⏱ Expiry: {expiration}
🎯 Confidence: {winrate}%
📈 Analysis: {analysis.upper()}

💡 Trading Tips:
• Risk only 2-3% of balance
• Follow the signal precisely
• Monitor trade progress
• Stay disciplined

📊 Good Luck Traders 🤞"""

        keyboard = [
            [InlineKeyboardButton("⏸️ Stop Signals", callback_data='stop_signals')],
            [InlineKeyboardButton("⚙️ Settings", callback_data='signal_settings')],
            [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Send signal with image
        signal_sent_time = datetime.now()
        try:
            with open(signal_image_path, 'rb') as photo:
                await bot.send_photo(
                    chat_id=user_id,
                    photo=photo,
                    caption=signal_message,
                    reply_markup=reply_markup
                )
        except Exception as e:
            logger.error(f"Error sending signal image: {e}")
            # Fallback to text signal if image fails
            await bot.send_message(
                chat_id=user_id,
                text=signal_message,
                reply_markup=reply_markup
            )

        logger.info(f"First signal sent to user {user_id}: {asset} {signal_type_text}")

        # Schedule signal expiration notification
        asyncio.create_task(send_expiration_notification(bot, user_id, asset, expiration, signal_sent_time))

    except Exception as e:
        logger.error(f"Error sending first signal to user {user_id}: {e}")
        # Try to send a simple text notification about the error
        try:
            await bot.send_message(
                chat_id=user_id,
                text=f"⚠️ Signal service started but experiencing technical issues. Retrying...\n\nYour signals will resume shortly.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⏸️ Stop Signals", callback_data='stop_signals')]])
            )
        except:
            pass

    # Continue sending signals at intervals
    while user_id in active_signal_tasks and active_signal_tasks[user_id]['active']:
        try:
            # Calculate next interval with randomness (lower winrate = more frequent signals)
            if winrate_int <= 65:
                # For aggressive/high volume trading (60-65%), more frequent signals
                interval = random.randint(base_interval - 30, base_interval + 60)
            elif winrate_int <= 75:
                # For moderate trading (70-75%), balanced frequency
                interval = random.randint(base_interval - 60, base_interval + 120)
            else:
                # For conservative trading (80%+), fewer but higher quality signals
                interval = random.randint(base_interval - 90, base_interval + 180)
            await asyncio.sleep(interval)

            # Check if user is still active
            if user_id not in active_signal_tasks or not active_signal_tasks[user_id]['active']:
                logger.info(f"User {user_id} signals stopped or removed from active tasks")
                break

            # Generate random signal
            asset = random.choice(assets[signal_type])
            direction = random.choice(directions)

            # Generate realistic entry prices
            if 'EUR/USD' in asset:
                entry_price = round(random.uniform(1.0800, 1.1200), 4)
            elif 'GBP/USD' in asset:
                entry_price = round(random.uniform(1.2500, 1.3000), 4)
            elif 'USD/JPY' in asset:
                entry_price = round(random.uniform(145.00, 150.00), 2)
            elif 'AUD/USD' in asset:
                entry_price = round(random.uniform(0.6500, 0.6900), 4)
            elif 'USD/CAD' in asset:
                entry_price = round(random.uniform(1.3500, 1.3900), 4)
            elif 'NZD/USD' in asset:
                entry_price = round(random.uniform(0.5900, 0.6200), 4)
            elif 'USD/CHF' in asset:
                entry_price = round(random.uniform(0.8800, 0.9200), 4)
            else:
                entry_price = round(random.uniform(0.8500, 1.2000), 4)

            signal_count += 1

            # Current time
            now = datetime.now()
            time_str = now.strftime("%H:%M:%S")

            # Determine signal type and visual elements
            is_call = 'CALL' in direction
            signal_type_text = "BUY" if is_call else "SELL"
            signal_emoji = "📈" if is_call else "📉"
            arrow_indicator = "⬆️" if is_call else "⬇️"

            # Determine category based on asset
            if 'OTC' in asset:
                category = "💱 Currency OTC" if any(pair in asset for pair in ['EUR/USD', 'GBP/USD', 'USD/JPY', 'AUD/USD', 'USD/CAD', 'NZD/USD', 'USD/CHF']) else "📊 Index OTC"
            else:
                category = "💱 Currency" if any(pair in asset for pair in ['EUR/USD', 'GBP/USD', 'USD/JPY', 'AUD/USD', 'USD/CAD', 'NZD/USD', 'USD/CHF']) else "📊 Index"

            # Generate analysis reason
            analysis_reasons = [
                "Resistance rejection", "Support bounce", "Trend continuation",
                "Breakout confirmed", "Bullish momentum", "Bearish momentum",
                "Technical reversal", "Volume spike", "Pattern completion",
                "Moving average cross", "RSI divergence", "Support breakout"
            ]
            analysis = random.choice(analysis_reasons)

            # Choose signal image based on direction
            if is_call:
                signal_image_path = 'attached_assets/buy_signal.jpg'
            else:
                signal_image_path = 'attached_assets/sell_signal.jpg'

            # Detailed signal message with all trading information
            signal_message = f"""⚡ BOT SIGNAL - {signal_type_text} ⚡

🧮 Asset: {asset}
📂 Category: {category}
⏱ Expiry: {expiration}
🎯 Confidence: {winrate}%
📈 Analysis: {analysis.upper()}

💡 Trading Tips:
• Risk only 2-3% of balance
• Follow the signal precisely
• Monitor trade progress
• Stay disciplined

📊 Good Luck Traders 🤞"""

            keyboard = [
                [InlineKeyboardButton("⏸️ Stop Signals", callback_data='stop_signals')],
                [InlineKeyboardButton("⚙️ Settings", callback_data='signal_settings')],
                [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            # Send signal with image
            signal_sent_time = datetime.now()
            try:
                with open(signal_image_path, 'rb') as photo:
                    await bot.send_photo(
                        chat_id=user_id,
                        photo=photo,
                        caption=signal_message,
                        reply_markup=reply_markup
                    )
            except Exception as e:
                logger.error(f"Error sending signal image: {e}")
                # Fallback to text signal if image fails
                await bot.send_message(
                    chat_id=user_id,
                    text=signal_message,
                    reply_markup=reply_markup
                )

            logger.info(f"Signal #{signal_count} sent to user {user_id}: {asset} {signal_type_text}")

            # Schedule signal expiration notification
            asyncio.create_task(send_expiration_notification(bot, user_id, asset, expiration, signal_sent_time))

        except Exception as e:
            logger.error(f"Error sending signal to user {user_id}: {e}")
            # Try to notify user of issue and wait before retrying
            try:
                await bot.send_message(
                    chat_id=user_id,
                    text="⚠️ Signal delivery issue. Retrying in 30 seconds..."
                )
            except:
                pass
            await asyncio.sleep(30)

    logger.info(f"Signal generation ended for user {user_id}")

async def send_expiration_notification(bot, user_id, asset, expiration, signal_sent_time):
    """Send signal expiration notification after expiry time"""
    try:
        # Calculate expiration time in seconds
        if expiration == '5s':
            expire_seconds = 5
        elif expiration == '10s':
            expire_seconds = 10
        elif expiration == '15s':
            expire_seconds = 15
        elif expiration == '30s':
            expire_seconds = 30
        elif expiration == '1m':
            expire_seconds = 60
        elif expiration == '1.5m':
            expire_seconds = 90
        elif expiration == '2m':
            expire_seconds = 120
        elif expiration == '3m':
            expire_seconds = 180
        elif expiration == '5m':
            expire_seconds = 300
        elif expiration == '10m':
            expire_seconds = 600
        elif expiration == '15m':
            expire_seconds = 900
        elif expiration == '30m':
            expire_seconds = 1800
        elif expiration == '1h':
            expire_seconds = 3600
        elif expiration == '4hr':
            expire_seconds = 14400
        else:
            expire_seconds = 300  # Default 5 minutes

        # Wait for expiration time
        await asyncio.sleep(expire_seconds)

        # Check if user is still active (don't send expiration if signals stopped)
        if user_id not in active_signal_tasks or not active_signal_tasks[user_id]['active']:
            return

        # Send expiration notification
        expiration_message = f"""⏰ SIGNAL EXPIRED ⏰

🧮 Currency pair: {asset}
⏱ Expiry time: {expiration}
❌ Status: EXPIRED

The trading signal for {asset} has now expired. If you followed this signal, please check your trade result.

📊 Ready for the next signal!"""

        keyboard = [
            [InlineKeyboardButton("⏸️ Stop Signals", callback_data='stop_signals')],
            [InlineKeyboardButton("⚙️ Settings", callback_data='signal_settings')],
            [InlineKeyboardButton("🏠 Main Menu", callback_data='back_to_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await bot.send_message(
            chat_id=user_id,
            text=expiration_message,
            reply_markup=reply_markup
        )

        logger.info(f"Expiration notification sent to user {user_id} for {asset}")

    except Exception as e:
        logger.error(f"Error sending expiration notification to user {user_id}: {e}")

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log qalad dhacay"""
    logger.warning('Update "%s" caused error "%s"', update, context.error)

def main() -> None:
    """Bot bilaab"""
    if not TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN lama helin secrets-ka!")
        print("Fadlan ku dar token-ka secrets tab-ka:")
        print("Key: TELEGRAM_BOT_TOKEN")
        print("Value: kaaga bot token")
        return

    print("🚀 Bot waa bilaabmaya...")

    # Application samee
    application = Application.builder().token(TOKEN).build()

    # Handlers ku dar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    # Add other command handlers if they are not covered by button_handler routing
    # application.add_handler(CommandHandler("info", info_command))
    # application.add_handler(CommandHandler("testsignal", test_signal_command))
    # application.add_handler(CommandHandler("approved_users", approved_users_command))
    # application.add_handler(CommandHandler("revoke_user", revoke_user_command))
    # application.add_handler(CommandHandler("ticket_reply", ticket_reply_command))


    # Error handler ku dar
    application.add_error_handler(error_handler)

    print("✅ Bot wuu shaqeynayaa!")
    print("💬 Telegram tag oo bot-kaaga la hadal!")
    print("⏹️ Ctrl+C riix si aad u joojiiso")

    # Bot run samee
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()