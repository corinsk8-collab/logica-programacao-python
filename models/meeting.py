from typing import List, Optional
from pydantic import BaseModel, Field


class ReferenceItem(BaseModel):
  """Modelo para representar cada referência/link a ser resolvido no WOL."""

  url: str
  raw_text: Optional[str] = None
  extracted_text: Optional[str] = Field(
      default=None, description="Texto extraído da referência cruzada do WOL"
  )
  resolved_text: Optional[str] = Field(
      default=None, description="Conteúdo resolvido da referência do WOL"
  )
  status_code: Optional[int] = None
  error: Optional[str] = None


class MeetingPoint(BaseModel):
  """Modelo para representar uma parte/ponto específico da reunião."""

  number: Optional[int] = None
  title: Optional[str] = None
  duration: Optional[str] = None
  description: Optional[str] = None
  references: List[ReferenceItem] = Field(default_factory=list)


class MeetingSection(BaseModel):
  """Modelo para representar as seções da reunião (Tesouros, Faça Seu Melhor, Nossa Vida)."""

  section_name: Optional[str] = None
  title: Optional[str] = None
  points: List[MeetingPoint] = Field(default_factory=list)
  references: List[ReferenceItem] = Field(default_factory=list)


class MeetingWeek(BaseModel):
  """Modelo para representar a semana completa da reunião."""

  year: Optional[int] = None
  week: Optional[int] = Field(default=None, alias="week_number")
  week_number: Optional[int] = None
  title: Optional[str] = None
  theme: Optional[str] = Field(
      default=None, description="Tema central da semana de reunião"
  )
  date_range: Optional[str] = None
  bible_reading: Optional[str] = None
  doc_id: Optional[str] = None
  main_url: Optional[str] = None
  sections: List[MeetingSection] = Field(default_factory=list)
  references: List[ReferenceItem] = Field(default_factory=list)

  class Config:
    populate_by_name = True


__all__ = ["ReferenceItem", "MeetingPoint", "MeetingSection", "MeetingWeek"]