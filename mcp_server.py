"""MCP server (stdio) exposing the data tools."""
from typing import Annotated, Literal
from mcp.server.fastmcp import FastMCP
from pydantic import Field
from schemas import GroupStat, RiskResult, Shipment, ShipmentResult, StatsResult
from shipping import find_row, load, probabilities, risk_level

mcp = FastMCP("shipping")
ShipmentId = Annotated[int, Field(ge=1, description="Shipment ID")]

@mcp.tool()
def get_shipment(shipment_id: ShipmentId) -> ShipmentResult:
    """Get the details of one shipment by ID. Does not include the outcome."""
    row = find_row(shipment_id)
    if row is None:
        return ShipmentResult(error=f"No shipment with ID {shipment_id}")
    return ShipmentResult(shipment=Shipment(**load().iloc[row].to_dict()))

@mcp.tool()
def predict_delay_risk(shipment_id: ShipmentId) -> RiskResult:
    """Estimate the probability that a shipment does NOT arrive on time."""
    row = find_row(shipment_id)
    if row is None:
        return RiskResult(shipment_id=shipment_id, error=f"No shipment with ID {shipment_id}")
    p = float(probabilities()[row])
    return RiskResult(shipment_id=shipment_id, late_probability=round(p, 2),
                      risk=risk_level(round(p, 2)))

@mcp.tool()
def delay_stats(group_by: Literal["Warehouse_block", "Mode_of_Shipment",
                                  "Product_importance", "Customer_rating"]) -> StatsResult:
    """Historical late rate and shipment count for each group."""
    g = load().groupby(group_by)["late"].agg(["mean", "count"])
    return StatsResult(group_by=group_by, groups=[
        GroupStat(group=str(k), late_rate=round(float(r["mean"]), 3), count=int(r["count"]))
        for k, r in g.iterrows()])

if __name__ == "__main__":
    mcp.run(transport="stdio")
