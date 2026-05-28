import argparse
import asyncio

from sqlalchemy import select

from app.core.security import hash_password
from app.database import AsyncSessionLocal, create_tables
from app.models.user import User


async def create_superuser(
    *,
    username: str,
    email: str,
    password: str,
    full_name: str | None,
    promote_existing: bool,
) -> None:
    await create_tables()

    async with AsyncSessionLocal() as session:
        existing = await session.execute(
            select(User).where((User.username == username.lower()) | (User.email == email))
        )
        existing_user = existing.scalar_one_or_none()
        if existing_user:
            if not promote_existing:
                raise SystemExit("User already exists (username or email). Use --promote-existing to promote.")

            existing_user.is_superuser = True
            existing_user.is_active = True
            existing_user.is_verified = True

            # Optional: set/overwrite password & name when promoting
            existing_user.hashed_password = hash_password(password)
            existing_user.full_name = full_name

            await session.commit()
            print(
                "Promoted existing user to superuser: "
                f"username={existing_user.username} email={existing_user.email} id={existing_user.id}"
            )
            return

        user = User(
            username=username.lower(),
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            is_superuser=True,
            is_active=True,
            is_verified=True,
        )
        session.add(user)
        await session.commit()

        print(f"Created superuser: username={user.username} email={user.email} id={user.id}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an initial superuser account.")
    parser.add_argument("--username", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--full-name", default=None)
    parser.add_argument(
        "--promote-existing",
        action="store_true",
        help="If the user already exists (by username or email), promote them to superuser.",
    )
    args = parser.parse_args()

    asyncio.run(
        create_superuser(
            username=args.username,
            email=args.email,
            password=args.password,
            full_name=args.full_name,
            promote_existing=args.promote_existing,
        )
    )


if __name__ == "__main__":
    main()
