"""
application/usecases/auth/onboarding.py
Everything a brand-new account starts with: an empty candidate profile, the starter Q&A answers and its own
referral code; plus crediting the inviter when the user signed up with someone else's code.
"""
from dataclasses import replace

from application.interfaces.auth import ProfileInitializer, ReferralRepository, StarterAnswers
from domain.auth import STARTER_ANSWERS
from domain.entities.user import User


class OnboardNewAccount:
    def __init__(self, profiles: ProfileInitializer, starters: StarterAnswers, referrals: ReferralRepository):
        self._profiles, self._starters, self._referrals = profiles, starters, referrals

    def execute(self, user: User, invited_with_code: str = "") -> User:
        """Returns `user` with its new referral code filled in."""
        self._profiles.initialize(user)
        for category, question, answer in STARTER_ANSWERS:
            self._starters.add(user.id, category, question, answer)
        user = replace(user, referral_code=self._referrals.ensure_code(user.id, user.full_name))
        code = (invited_with_code or "").strip().upper()
        if code:  # an unknown code is ignored; it must not block the sign-up
            self._referrals.apply_signup(user.id, user.full_name, code)
        return user
