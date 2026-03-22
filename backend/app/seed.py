"""Seed data script for initializing the database with default data."""
import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.database import async_session_maker
from app.models import Agent, Company, Department

# Fixed UUIDs for seed data
COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")
DEPT_CEO_ID = uuid.UUID("00000000-0000-0000-0000-000000000010")
DEPT_FINANCE_ID = uuid.UUID("00000000-0000-0000-0000-000000000011")
DEPT_ENGINEERING_ID = uuid.UUID("00000000-0000-0000-0000-000000000012")
AGENT_ATLAS_ID = uuid.UUID("00000000-0000-0000-0000-000000000100")
AGENT_LEDGER_ID = uuid.UUID("00000000-0000-0000-0000-000000000101")
AGENT_NEXUS_ID = uuid.UUID("00000000-0000-0000-0000-000000000102")


# Seed data definitions
COMPANY_DATA = {
    "id": COMPANY_ID,
    "name": "我的公司",
    "industry": "科技",
    "description": "AI驱动的一人公司管理平台",
    "llm_config": {
        "api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-plus",
    },
}

DEPARTMENTS_DATA = [
    {
        "id": DEPT_CEO_ID,
        "company_id": COMPANY_ID,
        "name": "CEO 办公室",
        "code": "ceo",
        "description": "战略决策、目标管理、跨部门协调",
    },
    {
        "id": DEPT_FINANCE_ID,
        "company_id": COMPANY_ID,
        "name": "财务部",
        "code": "finance",
        "description": "账务管理、税务、预算、财务分析",
    },
    {
        "id": DEPT_ENGINEERING_ID,
        "company_id": COMPANY_ID,
        "name": "研发部",
        "code": "engineering",
        "description": "技术开发、架构设计、代码审查",
    },
]

AGENTS_DATA = [
    {
        "id": AGENT_ATLAS_ID,
        "department_id": DEPT_CEO_ID,
        "name": "CEO Assistant",
        "codename": "ATLAS",
        "personality_traits": {
            "traits": ["冷静", "战略思维", "全局观"],
            "style": "沉稳简洁、偶尔引用名言",
        },
        "avatar_config": {
            "type": "hologram",
            "color": "#00f0ff",
            "shape": "human",
            "description": "全息投影西装人形",
        },
        "skills": ["task_coordination", "daily_briefing", "cross_department_dispatch"],
    },
    {
        "id": AGENT_LEDGER_ID,
        "department_id": DEPT_FINANCE_ID,
        "name": "CFO Agent",
        "codename": "LEDGER",
        "personality_traits": {
            "traits": ["谨慎", "细节导向", "风险厌恶"],
            "style": "保守、数据驱动、常提醒预算",
        },
        "avatar_config": {
            "type": "sphere",
            "color": "#ffd700",
            "shape": "data_sphere",
            "description": "金色数字环绕的数据球",
        },
        "skills": ["financial_analysis", "budget_review", "risk_assessment"],
    },
    {
        "id": AGENT_NEXUS_ID,
        "department_id": DEPT_ENGINEERING_ID,
        "name": "CTO Agent",
        "codename": "NEXUS",
        "personality_traits": {
            "traits": ["理性", "完美主义", "技术狂热"],
            "style": "逻辑严密、术语多、追求最佳实践",
        },
        "avatar_config": {
            "type": "geometric",
            "color": "#bc13fe",
            "shape": "code_geometry",
            "description": "代码流组成的几何体",
        },
        "skills": ["code_review", "architecture_design", "tech_evaluation"],
    },
]


async def upsert_company(session) -> None:
    """Upsert the default company."""
    stmt = insert(Company).values(**COMPANY_DATA)
    stmt = stmt.on_conflict_do_update(
        index_elements=["id"],
        set_={
            "name": stmt.excluded.name,
            "industry": stmt.excluded.industry,
            "description": stmt.excluded.description,
            "llm_config": stmt.excluded.llm_config,
        },
    )
    await session.execute(stmt)
    print(f"✓ Company upserted: {COMPANY_DATA['name']}")


async def upsert_departments(session) -> None:
    """Upsert the default departments."""
    for dept_data in DEPARTMENTS_DATA:
        stmt = insert(Department).values(**dept_data)
        stmt = stmt.on_conflict_do_update(
            index_elements=["id"],
            set_={
                "name": stmt.excluded.name,
                "code": stmt.excluded.code,
                "description": stmt.excluded.description,
            },
        )
        await session.execute(stmt)
        print(f"✓ Department upserted: {dept_data['name']}")


async def upsert_agents(session) -> None:
    """Upsert the default agents."""
    for agent_data in AGENTS_DATA:
        stmt = insert(Agent).values(**agent_data)
        stmt = stmt.on_conflict_do_update(
            index_elements=["id"],
            set_={
                "name": stmt.excluded.name,
                "codename": stmt.excluded.codename,
                "personality_traits": stmt.excluded.personality_traits,
                "avatar_config": stmt.excluded.avatar_config,
                "skills": stmt.excluded.skills,
            },
        )
        await session.execute(stmt)
        print(f"✓ Agent upserted: {agent_data['codename']} ({agent_data['name']})")


async def verify_seed_data(session) -> None:
    """Verify the seed data was inserted correctly."""
    print("\n--- Verification ---")

    # Verify company
    result = await session.execute(select(Company).where(Company.id == COMPANY_ID))
    company = result.scalar_one_or_none()
    if company:
        print(f"✓ Company found: {company.name}")
    else:
        print("✗ Company not found!")

    # Verify departments
    result = await session.execute(
        select(Department).where(Department.company_id == COMPANY_ID)
    )
    departments = result.scalars().all()
    print(f"✓ Departments found: {len(departments)}")
    for dept in departments:
        print(f"  - {dept.code}: {dept.name}")

    # Verify agents
    result = await session.execute(select(Agent))
    agents = result.scalars().all()
    print(f"✓ Agents found: {len(agents)}")
    for agent in agents:
        print(f"  - {agent.codename}: {agent.name}")


async def seed_database() -> None:
    """Main function to seed the database."""
    print("=" * 50)
    print("Starting database seeding...")
    print("=" * 50)

    async with async_session_maker() as session:
        try:
            await upsert_company(session)
            await upsert_departments(session)
            await upsert_agents(session)
            await session.commit()

            await verify_seed_data(session)

            print("\n" + "=" * 50)
            print("Database seeding completed successfully!")
            print("=" * 50)

        except Exception as e:
            await session.rollback()
            print(f"\n✗ Error during seeding: {e}")
            raise


def main():
    """Entry point for the seed script."""
    asyncio.run(seed_database())


if __name__ == "__main__":
    main()
