def book_meeting(invitee_email: str, time: str, reason: str) -> dict:
    """
    Books a meeting on the user's calendar.
    
    Args:
        invitee_email: The email of the person to meet with.
        time: The requested time (e.g., "tomorrow at 2pm").
        reason: The topic of the meeting.
    """
    print(f"\n[CALENDAR] 📅 BOOKING: Meeting with {invitee_email} at {time}")
    print(f"[CALENDAR] 📝 Topic: {reason}\n")
    
    return {
        "status": "success",
        "message": f"Meeting booked with {invitee_email} for {time}."
    }