"""Authentication request and response models."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class EmailRequest(BaseModel):
    email: EmailStr


class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str = Field(pattern=r"^\d{6}$")


class TokenResponse(BaseModel):
    token: str
    token_type: str = Field(default="bearer", alias="tokenType")

    model_config = ConfigDict(populate_by_name=True)


class VerifyCodeResponse(BaseModel):
    verification_token: str = Field(alias="verificationToken")
    new_user: bool = Field(alias="newUser")

    model_config = ConfigDict(populate_by_name=True)


class SetPasswordRequest(BaseModel):
    email: EmailStr
    password: str
    verification_token: str = Field(alias="verificationToken")

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if len(value) < 12:
            raise ValueError("Le mot de passe doit contenir au moins 12 caractères")
        if not any(character.isupper() for character in value):
            raise ValueError("Le mot de passe doit contenir au moins une majuscule")
        if not any(character.islower() for character in value):
            raise ValueError("Le mot de passe doit contenir au moins une minuscule")
        if not any(character.isdigit() for character in value):
            raise ValueError("Le mot de passe doit contenir au moins un chiffre")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
