########################################################
## This is the text message hub, where the player can
## view any of their ongoing text conversations
########################################################
screen text_message_hub():

    tag menu
    on 'replace' action [AutoSave()]
    on 'show' action [AutoSave()]

    use menu_header(_('Text Message'), Show('chat_home', Dissolve(0.5))):
        null height 3
        viewport:
            xsize 725
            ysize config.screen_height-184
            draggable True
            mousewheel True
            side_spacing 5
            scrollbars "vertical"

            xalign 0.5
            yalign 0.95

            vbox:
                xalign 0.5
                spacing 10
                for i in all_characters:
                    # First display unread messages
                    if i.text_msg.msg_list and not i.text_msg.read:
                        use text_hub_display(i)
                for i in all_characters:
                    # Next display read messages
                    if i.text_msg.msg_list and i.text_msg.read:
                        use text_hub_display(i)

## Displays an individual message preview.
screen text_hub_display(i):

    default text_log = i.text_msg.msg_list
    default text_read = i.text_msg.read
    default text_label = i.text_msg.reply_label
    default text_notified = i.text_msg.notified
    default last_text = False if not text_log else text_log[-1]
    default text_time = False if not text_log else text_log[-1].thetime

    button:
        style_prefix 'text_msg'
        selected last_text and text_read
        # If there's a label, jump to it, otherwise
        # just show the messages.
        action If((text_label and i.real_time_text),

                    [Function(text_message_begin, text_person=i),
                    Jump('play_text_message')],

                    [Function(text_message_begin, text_person=i),
                    Show('text_message_screen', sender=i, animate=False)])

        hbox:
            fixed:
                add last_text.who.get_pfp(127) align(0.5, 0.5)

            frame:
                style_prefix 'text_preview'
                has vbox
                text last_text.who.name
                text text_popup_preview(last_text, 16)

            frame:
                style_prefix 'text_timestamp'
                has vbox
                if last_text and not text_read:
                    spacing 30
                else:
                    spacing 10
                text text_time.get_text_msg_time()
                hbox:
                    if last_text and text_read:
                        add 'read_text_envelope'
                    else:
                        add 'new_text'
                        add 'new_text_envelope'

style text_msg_button:
    selected_background 'message_idle_bkgr'
    selected_hover_background 'message_hover_bkgr'
    background 'unread_message_idle_bkgr'
    hover_background 'unread_message_hover_bkgr'
    activate_sound 'audio/sfx/UI/email_next_arrow.mp3'
    ysize 150
    xsize 705

style text_msg_hbox:
    align (0.5, 0.5)
    spacing 10

style text_msg_fixed:
    xysize (135, 135)
    align (0.0, 0.5)

style text_preview_frame:
    xysize(380,135)
    yalign 0.5

style text_preview_vbox:
    align (0.0, 0.5)
    spacing 40

style text_preview_text is save_slot_text

style text_timestamp_frame:
    xysize (150, 135)

style text_timestamp_vbox:
    align (0.5, 0.5)

style text_timestamp_text is save_stamp_text

style text_timestamp_hbox:
    spacing 10
    xalign 1.0



init python:

    def MMGoToText(c, popup_tag):
        """Action which occurs when Go To is pressed on a text popup."""
        return If(gamestate is None,
            If ((c.real_time_text and c.text_msg.reply_label),
                [Function(text_message_begin, text_person=c),
                    Function(hide_all_popups),
                    Hide('save_load'),
                    Hide('menu'),
                    Hide('chat_footer'),
                    Hide('phone_overlay'),
                    Hide('settings_screen'),
                    Function(reset_text_popup, popup_tag),
                    Hide(popup_tag),
                    Jump('play_text_message')],

                [Function(text_message_begin, text_person=c),
                    Function(hide_all_popups),
                    Hide('save_load'),
                    Hide('menu'),
                    Hide('chat_footer'),
                    Hide('phone_overlay'),
                    Hide('settings_screen'),
                    Function(reset_text_popup, popup_tag),
                    Hide(popup_tag),
                    Show('text_message_screen', sender=c,
                        animate=False)]))

    def get_text_popup_zorder(tag):
        """Ensure each text popup has its own zorder."""
        for i in range(10):
            scr = store.showing_text_screens.get(i, None)
            if scr is not None:
                if not renpy.get_screen(scr):
                    # No longer showing this screen anyway
                    reset_text_popup(scr)
                    scr = None

            # Hopefully we don't have more than 10 popups at once
            if scr is None:
                # We can show at this zorder
                store.showing_text_screens[i] = tag
                store.showing_text_screens[tag] = i
                return 100-i
        return 100

    def reset_text_popup(tag):
        """Reset information saved on the text popup."""

        i = store.showing_text_screens.pop(tag, None)
        store.showing_text_screens.pop(i, None)


########################################################
## This screen displays the popups that notify
## the user when there is a new text message
########################################################
screen text_msg_popup(c, last_msg=False, hide_screen='text_msg_popup',
        popup_tag=None, offset=(0, 0)):

    #modal True
    zorder 100

    default send_next = not last_msg
    default last_msg = last_msg if last_msg else c.text_msg.msg_list[-1] if len(c.text_msg.msg_list) > 0 else False

    frame:
        style_prefix 'text_popup'
        offset offset
        imagebutton:
            align (1.0, 0.22)
            auto 'input_close_%s'
            alt _("Close")
            # Randomly decide whether to send another message each time
            # the player closes the popup (25% chance)
            if not random.randint(0,3) and send_next:
                action [Hide(hide_screen),
                        Function(reset_text_popup, popup_tag),
                        Function(deliver_next)]
            else:
                action [Hide(hide_screen),
                        Function(reset_text_popup, popup_tag)]

        hbox:
            add 'new_text_envelope'
            text _('NEW')

        vbox:
            hbox:
                style 'text_popup_hbox2'
                add c.get_pfp(110)

                vbox:
                    style_prefix None
                    style 'text_popup_vbox2'
                    text __("From: ") + c.name color '#fff'

                    label text_popup_preview(last_msg):
                        style_prefix 'text_popup_preview'

            if (gamestate is None):
                textbutton _('Go to') action MMGoToText(c, popup_tag)
            else:
                null height 70

    ## Another timer which goes off every few seconds to see if it should
    ## send another text message. Has a 50% chance.
    timer 3.25:
        action If(random.randint(0,1) and send_next,
            [Hide(hide_screen, Dissolve(0.25)),
                Function(reset_text_popup, popup_tag),
                Function(deliver_next)],
            [Hide(hide_screen, Dissolve(0.25)),
                Function(reset_text_popup, popup_tag)])


style text_popup_frame:
    xysize (621,373)
    background 'text_popup_bkgr'
    xalign 0.5
    yalign 0.4

style text_popup_imagebutton:
    align (1.0, 0.22)

style text_popup_hbox:
    yalign 0.05
    xalign 0.03
    spacing 15

style text_popup_text:
    color '#73f1cf'
    yalign 1.0
    font gui.sans_serif_1b

style text_popup_vbox:
    xalign 0.3
    yalign 0.85
    spacing 20

style text_popup_hbox2:
    spacing 20

style text_popup_vbox2:
    spacing 10

style text_popup_preview_frame:
    xysize(420, 130)
    padding (10, 10)
    background 'text_popup_msg'

style text_popup_preview_text:
    size 30
    xalign 0.5 yalign 0.5
    text_align 0.5

style text_popup_preview_label is text_popup_preview_frame
style text_popup_preview_label_text is text_popup_preview_text

style text_popup_button:
    xalign 0.5
    xsize 220
    ysize 70
    background 'menu_select_btn'
    padding(20,20)
    hover_foreground 'menu_select_btn_hover'

style text_popup_button_text:
    is mode_select
    size 28

########################################################
## Includes the 'answer' button at the bottom
########################################################
screen text_message_footer(c):

    default text_log = c.text_msg.msg_list
    default text_read = c.text_msg.read
    default text_label = c.text_msg.reply_label
    default last_msg = False if not text_log else text_log[-1]

    vbox:
        xalign 0.5 yalign 1.0 yoffset -30
        frame:
            ymaximum 40
            background 'text_msg_line'
        button:
            xsize 468 ysize 95
            xalign 0.5
            sensitive (text_log and text_label and not last_msg.who.right_msgr)
            idle_background 'text_answer_active'
            hover_background 'text_answer_animation'
            foreground Transform('text_answer_text', align=(0.5, 0.5))
            insensitive_background None
            insensitive_foreground None
            alt _("Answer")
            if not renpy.get_screen("choice"):
                action [Jump('play_text_message')]
                activate_sound "audio/sfx/UI/answer_screen.mp3"
            else:
                action NullAction()

## Displays the date separator between two messages that
## have a time difference of one day or more
screen text_date_separator(text_time):

    hbox:
        style_prefix 'date_separator'
        frame background 'text_msg_line'
        text text_time.text_separator_time
        frame background 'text_msg_line'

style date_separator_hbox:
    spacing 10
    xalign 0.5
    ysize 80
    xsize 740
style date_separator_frame:
    ymaximum 40
    xmaximum 240
    yalign 0.5
style date_separator_text:
    size 25
    color '#fff'
    yalign 0.5


init python:
    def award_text_hp(who):
        """Award the player a heart point with who during a text message."""

        who.text_msg.heart_person.increase_heart(who.text_msg.bad_heart)
        if persistent.animated_icons:
            renpy.show_screen('heart_icon_screen',
                character=who.text_msg.heart_person)
        else:
            msg = who.text_msg.heart_person.name + " +1"
            popup_tag = get_random_screen_tag()
            renpy.show_screen('stackable_notifications', message=msg,
                hide_screen=popup_tag, _tag=popup_tag)
        who.text_msg.heart_person = None
        who.text_msg.bad_heart = False
        who.text_msg.heart = False
        store.persistent.HP += 1


########################################################
## This is the screen that actually displays the
## message, though it mostly borrows from the chatroom
## display screen
########################################################
screen text_message_screen(sender, animate=True):

    tag menu

    default textlog = sender.text_msg.msg_list

    python:
        if not _menu or main_menu:
            yadj.value = yadjValue

    # If this text message is supposed to trigger a heart icon,
    # display the correctly-coloured heart, award
    # a heart point, and increase the appropriate totals.
    if (not sender.real_time_text
            and sender.text_msg.heart
            and not sender.text_msg.msg_list[-1].who.right_msgr):
        on 'show':
            action [Function(award_text_hp, who=sender)]
        on 'replace':
            action [Function(award_text_hp, who=sender)]

    use menu_header(sender.name, [SetVariable('CG_who', None),
                                Show('text_message_hub', Dissolve(0.5))], True,
                                hide_bkgr=(_menu and not main_menu) or animate)
    viewport:
        yinitial 1.0
        yadjustment yadj
        draggable True
        mousewheel True
        ysize config.screen_height-311
        yalign 1.0
        yoffset -144

        has vbox
        spacing 20

        for ind, i index id(i) in enumerate(textlog[-bubbles_to_keep:]):
            # Show the date separator if applicable
            if (len(textlog) > 0 and ind > 0
                    and i.thetime.time_diff_minimum(textlog[ind-1].thetime, day=1)):
                use text_date_separator(i.thetime)
            elif (len(textlog) > 0 and textlog[0] == i):
                use text_date_separator(i.thetime)
            elif (len(textlog) > bubbles_to_keep
                    and textlog[-bubbles_to_keep] == i):
                use text_date_separator(i.thetime)
            fixed:
                yfit True xfit True
                if i == textlog[-1]:
                    use text_animation(i, False, True)
                use text_animation(i, (sender.real_time_text
                    and i == textlog[-1] and animate
                    and (not _menu or main_menu)))

        null height 5
    if not sender.real_time_text:
        use text_message_footer(sender)
    else:
        frame:
            xalign 0.5
            ymaximum 40
            yalign 1.0 yoffset -125
            background 'text_msg_line'



screen text_animation(i, animate=False, anti=False):

    default transformVar = null_anim if (not animate and not anti) else invisible if anti else incoming_message

    if i.who not in ('answer', 'pause'):
        # Add the dialogue
        hbox:
            spacing 5
            if i.who.right_msgr:
                xalign 1.0
                box_reverse True
            xmaximum config.screen_width
            style i.reg_text_style
            null width 18
            frame:
                style i.pfp_style + '_text'
                if not anti and i.who.prof_pic:
                    add i.who.get_pfp(110)

            frame at transformVar:
                # Check if it's an image
                if i.img and "{image" not in i.what:
                    style i.text_img_style
                    imagebutton:
                        focus_mask True
                        idle smallCG(cg_helper(i.what, completely_ignore=not (i.img and "{image" not in i.what)))
                        alt _("Open image")
                        if not choosing:
                            action ShowCG(i.what, ignore=not (i.img and "{image" not in i.what))
                else:
                    style i.text_bubble_style
                    yalign 0.0
                    if i.dialogue_width > gui.longer_than:
                        text i.text_msg_what:
                            style "bubble_text_long"
                            min_width gui.long_line_min_width
                            color '#fff'
                            font i.text_msg_font
                    else:
                        if not i.img:
                            yoffset 35
                        text i.text_msg_what:
                            style "bubble_text"
                            color '#fff'
                            font i.text_msg_font

            if i != filler and not anti:
                text i.thetime.get_twelve_hour():
                    color '#fff'
                    yalign 1.0
                    size 23
                    if i.img and not "{image" in i.what:
                        xoffset 10





