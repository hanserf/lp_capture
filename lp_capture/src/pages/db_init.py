import streamlit as st
from src.database import SessionLocal, Base, engine
from src.models import MusicEntry

def render_db_init():
    st.header("⚙️ Initialize Database")
    
    db = SessionLocal()
    is_empty = True
    try:
        records = db.query(MusicEntry).all()
        is_empty = len(records) == 0
    except Exception:
        # If table doesn't exist, it's considered empty/uninitialized
        is_empty = True
    finally:
        db.close()

    if is_empty:
        st.write("The database is currently empty or the tables do not exist.")
        if st.button("Initialize Tables"):
            with st.spinner("Initializing..."):
                Base.metadata.create_all(bind=engine)
                st.success("Database tables initialized successfully!")
                st.rerun()
    else:
        st.success("Database already contains records.")
        st.info("You can use 'Browse Records' to view the data.")
