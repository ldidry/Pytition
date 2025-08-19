from .utils import get_spam_detectors

# controller function that launches the detectors and returns a value between 0 and 2
# 0: not spam, 1: possible spam, 2: definite spam.
def is_spam(petition, pytitionuser) -> int:
    spam = 0
    for detector in get_spam_detectors():
        if detector.is_spam(petition, pytitionuser) > spam:
            spam = detector.is_spam(petition, pytitionuser)
    
    return spam