from fastapi import APIRouter, Depends, HTTPException, Query, status
from loguru import logger
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Transaction
from app.schemas.transaction import (
    TransactionCreate,
    TransactionListResponse,
    TransactionResponse,
)
from app.services.transaction_service import transaction_service


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_transaction(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db)
):

    logger.info(f"Processing transaction {data.transaction_id}")

    txn = await transaction_service.process_transaction(db, data)

    return txn


@router.get("/", response_model=TransactionListResponse)
async def list_transactions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):

    offset = (page - 1) * page_size

    total = await db.scalar(
        select(func.count()).select_from(Transaction)
    )

    result = await db.execute(
        select(Transaction)
        .order_by(desc(Transaction.transaction_time))
        .offset(offset)
        .limit(page_size)
    )

    return TransactionListResponse(
        total=total or 0,
        page=page,
        page_size=page_size,
        transactions=result.scalars().all(),
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db),
):

    result = await db.execute(
        select(Transaction).where(Transaction.transaction_id == transaction_id)
    )
    txn = result.scalar_one_or_none()

    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return txn
