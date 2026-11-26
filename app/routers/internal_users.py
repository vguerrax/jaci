"""Borda exclusiva da saga Tupã, independente de sessão de navegador."""
from uuid import UUID
from fastapi import APIRouter, Depends, Header, HTTPException, Response
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool
from app.config import get_settings
from app.database import get_db
from app.services import tupa_auth_service as tupa
from app.services.account_deletion_service import anonymize, OwnershipConflict

router = APIRouter()


def validate_callback(authorization):
    settings = get_settings()
    if settings.auth_mock or not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(401, 'Callback não autorizado.')
    try:
        token = authorization[7:]
        header = jwt.get_unverified_header(token)
        if header.get('alg') != 'RS256':
            raise ValueError()
        keys = tupa._jwks().get('keys', [])
        key = next((key for key in keys if key.get('kid') == header.get('kid')), None)
        if not key:
            tupa._jwks.cache_clear()
            raise ValueError()
        claims = jwt.decode(token, key, algorithms=['RS256'], audience=settings.tupa_product_id,
            issuer=settings.tupa_jwt_issuer,
            options={'require_exp':True, 'require_iat':True, 'require_sub':True, 'require_aud':True, 'require_iss':True})
        for field in ('sub', 'product_id', 'ticket_id', 'jti'):
            UUID(claims[field])
        if claims['type'] != 'deletion_callback' or claims['product_id'] != settings.tupa_product_id:
            raise ValueError()
        import time
        if (type(claims['iat']) is not int or type(claims['exp']) is not int
                or claims['iat'] > time.time()+30 or not 0 < claims['exp']-claims['iat'] <= 300):
            raise ValueError()
        return claims
    except tupa.TupaError:
        raise HTTPException(503, 'Validação temporariamente indisponível.') from None
    except (JWTError, ValueError, TypeError, KeyError, StopIteration):
        raise HTTPException(401, 'Callback não autorizado.') from None


@router.delete('/internal/users/{user_id}', include_in_schema=False)
async def delete_user(user_id: UUID, authorization: str | None = Header(None), db: Session = Depends(get_db)):
    claims = await run_in_threadpool(validate_callback, authorization)
    if claims['sub'] != str(user_id):
        return Response(status_code=404, headers={'Cache-Control':'no-store'})
    try:
        status = await run_in_threadpool(anonymize, db, str(user_id))
    except OwnershipConflict:
        status = 409
    return Response(status_code=status, headers={'Cache-Control':'no-store'})
