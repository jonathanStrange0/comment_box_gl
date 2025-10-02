###NOT IN USE###
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Table,
)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


# class Account(Base):
#     __tablename__ = "Account"

#     id = Column(String, primary_key=True, default="cuid()")
#     userId = Column(String, nullable=False)
#     type = Column(String, nullable=False)
#     provider = Column(String, nullable=False)
#     providerAccountId = Column(String, nullable=False)
#     refresh_token = Column(String, nullable=True)
#     access_token = Column(String, nullable=True)
#     expires_at = Column(Integer, nullable=True)
#     token_type = Column(String, nullable=True)
#     scope = Column(String, nullable=True)
#     id_token = Column(String, nullable=True)
#     session_state = Column(String, nullable=True)
#     oauth_token_secret = Column(String, nullable=True)
#     oauth_token = Column(String, nullable=True)
#     createdAt = Column(DateTime, nullable=True, default="now()")
#     updatedAt = Column(DateTime, nullable=True, onupdate="now()")
#     user = relationship("User", back_populates="accounts")
#     userId = Column(String, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)

    # __table_args__ = (
    #     {"extend_existing": True},
    #     {"unique_constraint": ("provider", "providerAccountId")},
    # )


# class Session(Base):
#     __tablename__ = "Session"

#     id = Column(String, primary_key=True, default="cuid()")
#     sessionToken = Column(String, nullable=False, unique=True)
#     userId = Column(String, nullable=False)
#     expires = Column(DateTime, nullable=False)
#     user = relationship("User", back_populates="sessions")
#     userId = Column(String, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)


class Enterprise(Base):
    __tablename__ = "Enterprise"

    id = Column(String, primary_key=True, default="cuid()")
    name = Column(String, nullable=True)
    email = Column(String, nullable=True, unique=True)
    logo = Column(String, nullable=True)
    feedbackPrompts = Column(JSON, nullable=True)
    googleSheetOutputId = Column(String, nullable=True)
    slackOutputChannel = Column(String, nullable=True)
    SlackTeamId = Column(String, nullable=True, unique=True)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
    apiKey = Column(String, nullable=True)

    users = relationship("User", back_populates="enterprise")
    slackAuth = relationship("SlackAuth", uselist=False, back_populates="enterprise")
    googleAuth = relationship("GoogleAuth", uselist=False, back_populates="enterprise")

class User(Base):
    __tablename__ = "User"

    id = Column(String, primary_key=True, default="cuid()")
    name = Column(String, nullable=True)
    email = Column(String, nullable=True, unique=True)
    emailVerified = Column(Boolean, nullable=True)
    image = Column(String, nullable=True)
    admin = Column(Boolean, nullable=False, default=False)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
    enterprise = relationship("Enterprise", back_populates="users")
    enterpriseId = Column(
        String, ForeignKey("enterprise.id", ondelete="CASCADE"), nullable=True
    )
    accounts = relationship("Account", back_populates="user")
    sessions = relationship("Session", back_populates="user")
    comments = relationship("Comment", back_populates="user")
    votes = relationship("Vote", back_populates="user")
    slackUser = relationship("SlackUser", uselist=False, back_populates="user")
    GoogleUser = relationship("GoogleUser", uselist=False, back_populates="user")


class VerificationToken(Base):
    __tablename__ = "VerificationToken"

    identifier = Column(String, nullable=False)
    token = Column(String, nullable=False, primary_key=True)
    expires = Column(DateTime, nullable=False)

    __table_args__ = ({"unique_constraint": ("identifier", "token")},)




class Comment(Base):
    __tablename__ = "Comment"

    id = Column(String, primary_key=True, default="cuid()")
    comment = Column(JSON, nullable=True)
    value = Column(Float, nullable=True)
    customers = Column(JSON, nullable=True)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")

    user = relationship("User", back_populates="comments")
    userId = Column(String, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)


class SlackUser(Base):
    __tablename__ = "SlackUser"

    id = Column(String, primary_key=True, default="cuid()")
    authObject = Column(JSON, nullable=True)
    teamId = Column(String, nullable=True)
    teamName = Column(String, nullable=True)
    botId = Column(String, nullable=True)
    botUserId = Column(String, nullable=True)
    accessToken = Column(String, nullable=True)
    slackUserId = Column(String, nullable=True)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
    outputChannel = Column(String, nullable=True)

    user = relationship("User", back_populates="slackUser")
    userId = Column(String, ForeignKey("user.id", ondelete="CASCADE"), unique=True)


class SlackAuth(Base):
    __tablename__ = "SlackAuth"

    id = Column(String, primary_key=True, default="cuid()")
    authObject = Column(JSON, nullable=True)
    teamId = Column(String, nullable=True)
    teamName = Column(String, nullable=True)
    botId = Column(String, nullable=True)
    botUserId = Column(String, nullable=True)
    accessToken = Column(String, nullable=True)
    slackUserId = Column(String, nullable=True)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
    outputChannel = Column(String, nullable=True)

    enterprise = relationship("Enterprise", back_populates="slackAuth")
    enterpriseId = Column(
        String,
        ForeignKey("enterprise.id", ondelete="CASCADE"),
        unique=True,
        nullable=True,
    )


class GoogleUser(Base):
    __tablename__ = "GoogleUser"

    id = Column(String, primary_key=True, default="cuid()")
    authObject = Column(JSON, nullable=True)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
    googleSheetId = Column(String, nullable=True)

    user = relationship("User", back_populates="GoogleUser")
    userId = Column(String, ForeignKey("user.id", ondelete="CASCADE"), unique=True)


class GoogleAuth(Base):
    __tablename__ = "GoogleAuth"

    id = Column(String, primary_key=True, default="cuid()")
    authObject = Column(JSON, nullable=True)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
    googleSheetId = Column(String, nullable=True)

    enterprise = relationship("Enterprise", back_populates="googleAuth")
    enterpriseId = Column(
        String,
        ForeignKey("enterprise.id", ondelete="CASCADE"),
        unique=True,
        nullable=True,
    )


class PotentialUsers(Base):
    __tablename__ = "PothentialUsers"

    id = Column(String, primary_key=True, default="cuid()")
    email = Column(String, nullable=False)
    createdAt = Column(DateTime, nullable=True, default="now()")
    updatedAt = Column(DateTime, nullable=True, onupdate="now()")
