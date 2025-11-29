import logging
import datetime
from typing import Any


class DatabaseError(Exception): pass

class MockSlotDB:
    "Act like Rawdah slot database(permit database)"
    def __init__(self, id, capacity):
        self.id = id
        self.available_capacity = capacity
    
    def save(self):
        # Simulates saving to Database
        pass

class MockBookingDB:
    "Act like the Booking Table"
    def create(user_id, slot, status):
        return {"id": 999, "status": status, "timestamp": datetime.datetime.now()}



# here Guidline 5 implemented which is log user actions
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - AUDIT - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('nusuk_audit')

# here Guidline 7 implemented which validate inputs 
def validate_input(data: Any, expected_type: type) -> bool:
    "this  prevent Sql injection attacks"
    if not isinstance(data, expected_type):
        return False
    return True

# here Guidline 2 implemented which is defense in depth
def require_nafath_verification(func):
    """Decorator to enforce Biometric Auth before function execution"""
    def wrapper(*args, **kwargs):
        # to verfy the biometric feature
        is_biometric_verified = kwargs.pop('nafath_verified', False)
        
        if not is_biometric_verified:
            logger.warning(f"security alert: Unauthorized access attempt detected")
            return {"error": "Access Denied: Nafath Biometric Verification Required"}, 403
        
        return func(*args, **kwargs)
    return wrapper


def book_rawdah_slot(user_id: int, slot_object: MockSlotDB) -> dict:

    # here Guidline 7 implemented which is validate inputs 
    # make sure that User ID is integer to prevent Sql injection
    if not validate_input(user_id, int):
        # here Guidline 3 implemented which is fail securaly (general error message)
        return {"error": "Invalid Request Data"}

    try:
        if slot_object.available_capacity > 0:
            # Create the booking
            new_booking = MockBookingDB.create(
                user_id=user_id, 
                slot=slot_object, 
                status='CONFIRMED'
            )
            
            # Decrement capacity
            slot_object.available_capacity -= 1
            slot_object.save()
            
            # here Guidline 5 implemented which is log user actions
            logger.info(f"PERMIT_ISSUED | User: {user_id} | Slot: {slot_object.id} | Result: Success")
            
            return {"status": "success", "booking_details": new_booking}
        
        else:
            # here Guidline 4 implemented which is balance security/usability
            # providing feedback without revealing system internals
            logger.info(f"BOOKING_FAILED | User: {user_id} | Reason: Slot Full")
            return {"error": "Slot is fully booked, please check later"}

    except Exception as e:
        # here Guidline 10 implemented which is design for recovery
        # log the full error for admins but hide it from the user
        logger.error(f"SYSTEM_CRASH: {str(e)}")
        return {"error": "Service temporarily unavailable. Support ID: 5566"}

# test cases
if __name__ == "__main__":
    print("--- STARTING SECURITY TEST ---\n")

    rawdah_slot = MockSlotDB(id=101, capacity=1)

    # A: attempt to login without Nafath (Should Fail)
    print("Test A: Hacking attempt without Nafath")
    result_a = book_rawdah_slot(user_id=12345, slot_object=rawdah_slot, nafath_verified=False)
    print(f"Result: {result_a}\n")

    # B: legitimate booking (Should Succeed)
    print("Test B: Legitimate Pilgrim Booking")
    result_b = book_rawdah_slot(user_id=12345, slot_object=rawdah_slot, nafath_verified=True)
    print(f"Result: {result_b}\n")

    # C: booking when full (Should Fail)
    print("Test C: Second Pilgrim trying to book full slot")
    result_c = book_rawdah_slot(user_id=67890, slot_object=rawdah_slot, nafath_verified=True)
    print(f"Result: {result_c}\n")