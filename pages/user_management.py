
"""Admin-only staff user management page."""

import streamlit as st

from auth.authentication import StaffSession
from services.services.user_service import UserService


def _inject_user_management_styles() -> None:
    st.markdown(
        """
        <style>

        
/* FORCE PREMIUM NAVY PAGE BACKGROUND */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #071426 !important;
    background-image:
        radial-gradient(
            ellipse at 90% 5%,
            rgba(197, 158, 75, 0.18),
            transparent 38%
        ),
        radial-gradient(
            ellipse at 5% 90%,
            rgba(35, 76, 112, 0.25),
            transparent 40%
        ),
        radial-gradient(
            ellipse 80% 65% at 100% 0%,
            transparent 69%,
            rgba(229, 199, 125, 0.20) 70%,
            transparent 70.5%
        ),
        radial-gradient(
            ellipse 75% 60% at 100% 0%,
            transparent 76%,
            rgba(229, 199, 125, 0.12) 77%,
            transparent 77.5%
        ) !important;
}

/* REMOVE WHITE MAIN CONTENT BACKGROUND */
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
.main,
.block-container {
    background: transparent !important;
}

/* KEEP CONTENT ABOVE BACKGROUND */
[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
}

/* IMPROVE TAB TEXT VISIBILITY */
.stTabs [data-baseweb="tab"] p {
    color: #f4dfaa !important;
    font-weight: 700 !important;
}

.stTabs [aria-selected="true"] p {
    color: #102039 !important;
    font-weight: 800 !important;
}


        /* Page heading */
        .um-heading {
            font-size: 32px;
            font-weight: 800;
            letter-spacing: 0.5px;
            background: linear-gradient(
                100deg, #fff4c7, #f2d477, #d9aa42, #fff0b0
            );
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 3px;
            filter: drop-shadow(0 0 9px rgba(229, 199, 125, .30));
        }

        .um-subtitle {
            color: #b9c9d9;
            font-size: 14px;
            margin-bottom: 22px;
        }

        /* Gold shining tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid rgba(229, 199, 125, .35);
            padding: 8px 4px 13px 4px;
        }

        .stTabs [data-baseweb="tab"] {
            background: linear-gradient(145deg, #10243b, #0a192c);
            border: 1px solid rgba(229, 199, 125, .45);
            border-radius: 11px;
            padding: 12px 23px;
            color: #e8d9ad;
            font-weight: 700;
            transition: all .25s ease;
        }

        .stTabs [data-baseweb="tab"]:hover {
            border-color: #ffe49a;
            background: linear-gradient(145deg, #253a50, #14283e);
            box-shadow: 0 0 13px rgba(229, 199, 125, .22);
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(
                110deg, #f7e5a5, #d9b45d, #ffe9a7
            ) !important;
            border: 1px solid #fff0b8 !important;
            box-shadow:
                0 0 8px rgba(255, 220, 130, .65),
                0 0 20px rgba(229, 199, 125, .25);
        }

        .stTabs [aria-selected="true"] p {
            color: #102039 !important;
            font-weight: 800 !important;
        }

        .stTabs [data-baseweb="tab-highlight"] {
            background-color: #f5d77f;
            height: 3px;
        }

        /* Section headings */
        .um-section {
            color: #f4d987;
            font-size: 21px;
            font-weight: 800;
            margin: 10px 0 5px 0;
            text-shadow: 0 0 12px rgba(229, 199, 125, .20);
        }

        .um-description {
            color: #aebfd0;
            font-size: 13px;
            margin-bottom: 18px;
        }

        /* Staff cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid rgba(229, 199, 125, .32);
            border-radius: 14px;
            background: linear-gradient(
                135deg,
                rgba(17, 39, 61, .92),
                rgba(8, 24, 42, .96)
            );
            box-shadow: 0 5px 18px rgba(0, 0, 0, .15);
        }

        /* Form inputs */
        .stTextInput label,
        .stSelectbox label {
            color: #ead69e !important;
            font-weight: 600 !important;
        }

        .stTextInput input {
            border: 1px solid rgba(229, 199, 125, .35);
            border-radius: 8px;
        }

        /* Buttons */
        .stButton > button,
        .stFormSubmitButton > button {
            border: 1px solid #d9b96e;
            border-radius: 9px;
            font-weight: 700;
            transition: all .2s ease;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            border-color: #fff0b8;
            box-shadow: 0 0 13px rgba(229, 199, 125, .35);
            transform: translateY(-1px);
        }

        /* Metrics */
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, #122b43, #0b1b30);
            border: 1px solid rgba(229, 199, 125, .35);
            border-radius: 12px;
            padding: 14px 16px;
        }

        [data-testid="stMetricLabel"] {
            color: #e4cf96 !important;
        }

        [data-testid="stMetricValue"] {
            color: #ffe7a1 !important;
            font-weight: 800;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


def render_user_management(session: StaffSession) -> None:
    """Render staff listing and account management controls."""

    if session.role != "admin":
        st.error("Only administrators can access User Management.")
        return

    _inject_user_management_styles()

    st.markdown(
        '<div class="um-heading">✦ USER MANAGEMENT</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="um-subtitle">'
        'Admin Control Center · Manage staff accounts, roles and access.'
        '</div>',
        unsafe_allow_html=True,
    )

    try:
        service = UserService(session)
    except Exception as exc:
        st.error(str(exc))
        return

    # Load existing staff
    try:
        users = service.list_users()
    except Exception as exc:
        st.error(str(exc))
        return

    if users is None:
        users = []

    total_staff = len(users)
    active_staff = sum(
        1 for user in users if bool(user.get("is_active"))
    )
    inactive_staff = total_staff - active_staff

    # Overview metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("TOTAL STAFF", total_staff)

    with col2:
        st.metric("ACTIVE ACCOUNTS", active_staff)

    with col3:
        st.metric("INACTIVE ACCOUNTS", inactive_staff)

    st.write("")

    # Main tabs
    add_tab, directory_tab = st.tabs(
        ["✦  ADD STAFF MEMBER", "✦  STAFF DIRECTORY"]
    )

    # -------------------------------------------------
    # TAB 1: ADD NEW STAFF
    # -------------------------------------------------
    with add_tab:
        st.markdown(
            '<div class="um-section">Create Staff Account</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="um-description">'
            'Register a new employee and assign their system role.'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            with st.form("add_staff_form", clear_on_submit=True):

                st.markdown("#### Staff Information")

                col1, col2 = st.columns(2)

                with col1:
                    full_name = st.text_input(
                        "Full Name",
                        placeholder="Enter employee full name",
                    )

                with col2:
                    email = st.text_input(
                        "Email Address",
                        placeholder="employee@example.com",
                    )

                col3, col4 = st.columns(2)

                with col3:
                    password = st.text_input(
                        "Temporary Password",
                        type="password",
                        placeholder="Enter temporary password",
                    )

                with col4:
                    role = st.selectbox(
                        "Staff Role",
                        ["cashier", "manager", "admin"],
                        format_func=lambda value: value.title(),
                    )

                st.write("")

                submitted = st.form_submit_button(
                    "✦  CREATE STAFF ACCOUNT",
                    use_container_width=True,
                    type="primary",
                )

        if submitted:
            try:
                service.add_staff(
                    full_name,
                    email,
                    password,
                    role,
                )
                st.success("Staff account created successfully.")
                st.rerun()

            except Exception as exc:
                st.error(str(exc))

        st.caption(
            "Note: New staff members will receive the role selected above."
        )

    # -------------------------------------------------
    # TAB 2: STAFF DIRECTORY
    # -------------------------------------------------
    with directory_tab:
        st.markdown(
            '<div class="um-section">Staff Directory</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="um-description">'
            'View employees and manage their roles and account status.'
            '</div>',
            unsafe_allow_html=True,
        )

        if not users:
            st.info("No staff members found.")
        else:
            search_name = st.text_input(
                "Search Staff",
                placeholder="Search by employee name...",
                key="staff_search",
            )

            filtered_users = [
                user for user in users
                if search_name.strip().lower()
                in user.get("full_name", "Unknown").lower()
            ]

            st.caption(
                f"Showing {len(filtered_users)} of {total_staff} staff members"
            )

            if not filtered_users:
                st.info("No matching staff members found.")

            role_options = ["admin", "manager", "cashier"]

            for user in filtered_users:
                user_id = str(user["user_id"])
                name = user.get("full_name", "Unknown")
                current_role = user.get("role", "cashier")
                is_active = bool(user.get("is_active"))
                is_self = user_id == str(session.user_id)

                status_label = "ACTIVE" if is_active else "INACTIVE"

                with st.container(border=True):
                    top_left, top_right = st.columns([3, 1])

                    with top_left:
                        st.markdown(f"### {name}")
                        st.caption(
                            "Your account" if is_self else "Staff Member"
                        )

                    with top_right:
                        if is_active:
                            st.success("● ACTIVE")
                        else:
                            st.warning("● INACTIVE")

                    st.divider()

                    info1, info2 = st.columns(2)

                    with info1:
                        st.markdown("**CURRENT ROLE**")
                        st.markdown(f"#### {current_role.title()}")

                    with info2:
                        st.markdown("**ACCOUNT STATUS**")
                        st.markdown(f"#### {status_label.title()}")

                    if is_self:
                        st.info(
                            "You cannot change your own role or account status."
                        )

                    # Role management
                    with st.form(f"role_form_{user_id}"):
                        selected_role = st.selectbox(
                            "Change Staff Role",
                            role_options,
                            index=(
                                role_options.index(current_role)
                                if current_role in role_options
                                else 2
                            ),
                            format_func=lambda value: value.title(),
                            key=f"role_select_{user_id}",
                            disabled=is_self,
                        )

                        role_submitted = st.form_submit_button(
                            "✦  UPDATE ROLE",
                            disabled=is_self,
                            use_container_width=True,
                        )

                    if role_submitted:
                        try:
                            service.update_staff_role(
                                user_id,
                                selected_role,
                            )
                            st.success("Staff role updated successfully.")
                            st.rerun()

                        except Exception as exc:
                            st.error(str(exc))

                    # Account activation management
                    if not is_self:
                        action_label = (
                            "DEACTIVATE ACCOUNT"
                            if is_active
                            else "ACTIVATE ACCOUNT"
                        )

                        if st.button(
                            action_label,
                            key=f"status_button_{user_id}",
                            use_container_width=True,
                            type="secondary",
                        ):
                            try:
                                service.set_staff_status(
                                    user_id,
                                    not is_active,
                                )
                                st.success("Account status updated.")
                                st.rerun()

                            except Exception as exc:
                                st.error(str(exc))
