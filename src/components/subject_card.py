import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None):

    html = f"""
        <div style="background:white; border: 2px solid #5865F2; padding:25px; border-radius: 20px; margin-bottom:20px;">
        <h3 style="margin:0 0 15px 0; color: #1e293b; font-size: 1.8rem; font-weight: bold;">{name}</h3>
        <p style="color:#64748b; margin:0 0 20px 0; font-size: 0.95rem;">
            Code : 
            <span style="background:#E0E3FF; color:#5865F2; padding:3px 10px; border-radius:5px; font-weight: bold;">
                {code}
            </span>
            | Section : <span style="font-weight: bold;">{section}</span>
        </p>
    """

    if stats:
        html += '<div style="background: #E0E3FF; padding:15px; border-radius:12px; margin-bottom:15px; display:flex; gap:20px;">'
        for icon, label, value in stats:
            html += f'<div style="padding:8px 0; font-size:1rem">{icon} <b>{value}</b> {label}</div>'
        html += "</div>"

    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()